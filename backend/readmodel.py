"""Local, connection-scoped read models. Never invokes provider tools."""
from collections import Counter
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import json
import os
import sqlite3
from fastapi import HTTPException, Query, Request
from foundation.typed import now
from .sync import OWNER

from threading import RLock
from .registry import SPORTS,IMPORTS,TITLES,ZONE,registry,group
from . import history,quality,workouts
SCOPE=" WHERE owner=? AND connection_id=?"


def fingerprint(value):
    return sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()[:32]


def similar(a,b):
    return (a["sport"]==b["sport"]!="other" and abs(a["start"]-b["start"])<=90 and
            a["seconds"] is not None and b["seconds"] is not None and
            abs(a["seconds"]-b["seconds"])<=max(15,.03*a["seconds"]) and
            (a["meters"] is None or b["meters"] is None or
             abs(a["meters"]-b["meters"])<=max(30,.02*a["meters"])))


def unified(db,key):
    zone=quality.zone(db,ZONE)
    result=[]
    labels={}
    if key:
        rows=db.execute("""SELECT a.activity_id AS id,a.revision,a.sport AS code,a.label_id,
            a.source_day AS day,a.start_s AS start,a.end_s AS end,a.detected_ms,a.persisted_ms,a.enriched_ms,
            a.summary_state AS summary,a.detail_state AS detail,a.lap_state AS laps,
            coalesce(s.distance_m,d.distance_m,v.distance_m) AS meters,coalesce(s.workout_s,d.workout_s,v.duration_s) AS seconds,
            v.elapsed_s AS elapsed,coalesce(s.moving_s,d.moving_s) AS moving,coalesce(s.pace_s_km,d.pace_s_km,v.pace_s_km) AS pace,
            coalesce(s.hr_bpm,d.hr_bpm) AS hr,coalesce(s.power_w,d.power_w) AS power,coalesce(s.gain_m,d.gain_m) AS gain,coalesce(s.cadence_spm,d.cadence_spm) AS cadence,
            coalesce(s.speed_m_s,d.speed_m_s,v.speed_m_s) AS speed,s.updated_ms AS summary_at,s.units AS summary_units,
            d.recovery_count,d.updated_ms AS detail_at,d.unparsed_count,
            s.distance_m AS summary_m,s.pace_s_km AS summary_pace,
            EXISTS(SELECT 1 FROM recovery_samples x WHERE (x.owner,x.connection_id,x.activity_id,x.revision)=
                (a.owner,a.connection_id,a.activity_id,a.revision) AND x.bpm IS NOT NULL) AS valid_recovery,
            EXISTS(SELECT 1 FROM lap_groups l JOIN quality_findings f USING(owner,connection_id,request_id)
                WHERE (l.owner,l.connection_id,l.activity_id,l.revision)=(a.owner,a.connection_id,a.activity_id,a.revision)
                AND f.reason='unindexed_lap_omitted') AS omitted_lap,
            (SELECT count(*) FROM activity_laps l WHERE (l.owner,l.connection_id,l.activity_id,l.revision)=(a.owner,a.connection_id,a.activity_id,a.revision) AND l.source_time IS NOT NULL) AS has_lap_time,
            (SELECT count(*) FROM activity_laps l WHERE (l.owner,l.connection_id,l.activity_id,l.revision)=(a.owner,a.connection_id,a.activity_id,a.revision) AND json_extract(l.extension,'$.seconds') IS NOT NULL) AS known_lap_time,
            EXISTS(SELECT 1 FROM activity_laps l WHERE (l.owner,l.connection_id,l.activity_id,l.revision)=(a.owner,a.connection_id,a.activity_id,a.revision) AND json_extract(l.extension,'$.swolf') IS NOT NULL) AS has_swolf
            FROM activities a JOIN activity_revisions v USING(owner,connection_id,activity_id,revision)
            LEFT JOIN activity_summaries s USING(owner,connection_id,activity_id,revision)
            LEFT JOIN activity_details d USING(owner,connection_id,activity_id,revision)
            WHERE a.owner=? AND a.connection_id=?""",key)
        for row in rows:
            item=dict(row)
            labels[f"coros:{key[1]}:{item.pop('label_id')}"]=item
            item.update(source="COROS",sport=SPORTS.get(item["code"],"other"),source_day=item["day"],provider_name=None,candidate=False,
                        provenance=["COROS"],quality="partial" if item["detail"]!="complete" else "observed")
            item.update(json.loads(item.pop("summary_units") or "{}").get("summary_v2",{}))
            result.append(item)
    for source,external,sport,stamp,duration,distance in db.execute(
            "SELECT source,external_id,sport,observed_at,duration_s,distance_m FROM sessions WHERE owner=?",
            (OWNER,)):
        kind=IMPORTS.get(sport.strip().lower(),"other")
        if kind in ("recovery","sleep"):
            continue
        row=dict(provider_name=sport,code=None,source_day=None,id=fingerprint([OWNER,source,external]),source=source.upper(),sport=kind,start=stamp,
                 day=datetime.fromtimestamp(stamp,zone).date().isoformat(),seconds=duration,meters=distance,
                 pace=duration*1000/distance if distance and kind in ("road","trail") else None,
                 hr=None,gain=None,summary="import",detail="unsupported",laps="unsupported",candidate=False,
                 provenance=[source.upper()],quality="import")
        if external in labels and similar(labels[external],row):
            labels[external]["provenance"].append(source.upper())
            continue
        result.append(row)
    result.sort(key=lambda x:(x["start"],x["id"]),reverse=True)
    for i,a in enumerate(result):
        a.update(title=TITLES[a["sport"]],day=datetime.fromtimestamp(a["start"],zone).date().isoformat(),
                 source_timezone=None,icon=group(a["sport"]),presentation=group(a["sport"]),
                 mapping="unknown" if a["sport"]=="other" else "mapped",workout_type=None,subtype=None,events=[])
        for j in range(i+1,len(result)):
            b=result[j]
            if a["start"]-b["start"]>90:
                break
            missing=(a["seconds"] is None or b["seconds"] is None)
            plausible=(a["sport"]==b["sport"] and missing and
              (a["meters"] is None or b["meters"] is None or abs(a["meters"]-b["meters"])<=max(30,.02*a["meters"])))
            if (a["source"]!=b["source"] or a["source"]!="COROS") and (similar(a,b) or plausible):
                a["candidate"]=b["candidate"]=True
    overrides=workouts.annotations(db)
    for a in result:
        events=overrides.get(workouts.identity(a,key),[])
        if events:
            a.update(workout_type=events[-1]['value'],classification_source='user',modified_ms=events[-1]['at'])
        a['display']=workouts.context(a)
        a["local_time"]=datetime.fromtimestamp(a["start"],zone).strftime("%H:%M")
        a["fields"]={field:quality.state(a,field) for field in quality.APPLIES}
        a["match"]="unresolved" if a["candidate"] else "equivalent" if len(a["provenance"])>1 else "distinct"
    return result


def weighted(rows,key,weight):
    pairs=[(r[key],r[weight]) for r in rows if r.get(key) is not None and (r.get(weight) or 0)>0]
    return round(sum(v*w for v,w in pairs)/sum(w for _,w in pairs),2) if pairs else None


def aggregate(rows):
    excluded=[a for a in rows if a["candidate"]]
    rows=[a for a in rows if not a["candidate"]]
    def total(items,field):
        values=[r[field] for r in items if r.get(field) is not None]
        return round(sum(values),2) if values else None
    sports={}
    for name in TITLES:
        items=[a for a in rows if a["sport"]==name]
        runs=name in ("road","trail")
        matched=[r for r in items if (r.get("seconds") or 0)>0 and (r.get("meters") or 0)>0]
        basis={}
        if runs:
            for label in ("activity","moving","elapsed"):
                pairs=[r for r in items if r.get("display",{}).get("basis")==label and (r.get("meters") or 0)>0 and (r["display"]["seconds"] or 0)>0]
                basis[label]=dict(count=len(pairs),pace=round(1000*sum(r["display"]["seconds"] for r in pairs)/sum(r["meters"] for r in pairs),2) if pairs else None)
        sports[name]=dict(pace_contexts=basis,load=total(items,"load"),
            coverage={f:sum(a.get(f) is not None for a in items) for f in ("meters","seconds","gain","load","hr")},
            pace_pairs=len(matched) if runs else 0,hr_pairs=sum(a.get("hr") is not None and (a.get("seconds") or 0)>0 for a in items),
            days=len({a["day"] for a in items}),count=len(items),meters=total(items,"meters"),seconds=total(items,"seconds"),
            pace=round(1000*sum(r["seconds"] for r in matched)/sum(r["meters"] for r in matched),2) if runs and matched else None,hr=weighted(items,"hr","seconds"),
            gain=total(items,"gain") if runs else None,
            longest=max((r["meters"] for r in items if r.get("meters") is not None),default=None) if runs else None)
    return dict(count=len(rows),days=len({a["day"] for a in rows}),seconds=total(rows,"seconds"),sports=sports,
                missing_time=sum(a["seconds"] is None for a in rows),ambiguous=len(excluded),provisional_count=len(rows)+len(excluded),excluded_seconds=total(excluded,"seconds"))


def analytics(rows,today):
    monday=today-timedelta(days=today.weekday())
    month=today.replace(day=1)
    def interval(first,last):
        return dict(start=first.isoformat(),**aggregate([a for a in rows if first.isoformat()<=a["day"]<last.isoformat()]))
    weeks=[interval(monday-timedelta(weeks=i),monday+timedelta(weeks=1-i)) for i in reversed(range(6))]
    months=[]
    for _ in range(4):
        end=(month+timedelta(days=32)).replace(day=1)
        months.insert(0,interval(month,end))
        month=(month-timedelta(days=1)).replace(day=1)
    pairs=[]
    for sport in ("road","trail"):
        runs=[r for r in rows if r["sport"]==sport and r.get("hr") and r.get("pace") and r.get("meters")
              and not r["candidate"] and r.get("gain") is not None]
        if runs:
            a=runs[0]
            for b in runs[1:]:
                if (a.get("workout_type")==b.get("workout_type") and abs(a["meters"]/b["meters"]-1)<=.1 and abs(a["gain"]/a["meters"]-b["gain"]/b["meters"])<=.005
                        and abs(a["hr"]-b["hr"])<=5):
                    pairs.append(dict(sport=sport,days=[b["day"],a["day"]],delta_pace=round(a["pace"]-b["pace"],2),
                                      delta_hr=round(a["hr"]-b["hr"],2)))
                    break
    progression={k:[dict(day=r["day"],meters=r["meters"]) for r in reversed(rows)
                    if r["sport"]==k and r.get("workout_type")=="long" and not r["candidate"]
                    and (r.get("meters") or 0)>0] for k in ("road","trail")}
    return dict(weeks=weeks,months=months,long_runs=progression,comparisons=pairs,calculated_ms=now())


def coverage(db,key,rows):
    days=sorted(a["day"] for a in rows)
    checkpoints=[] if not key else db.execute("SELECT kind,coverage FROM sync_checkpoints"+SCOPE+
                   " AND (kind='recent' OR kind LIKE 'split/%')",key).fetchall()
    gaps=[r[0] for r in checkpoints if r[1]=="POTENTIALLY_TRUNCATED"]
    job=history.load(db,key)
    job.pop("token",None)
    truncated=bool(gaps or job["truncated"])
    coros=[a for a in rows if a["source"]=="COROS"]
    valid=[a for a in rows if not a["candidate"]]
    evidence=dict(history=job,source_counts=Counter(a["source"] for a in rows),
        equivalent=sum(len(a["provenance"])-1 for a in rows),
        coros=dict(count=len(coros),first=min((r["day"] for r in coros),default=None),
                   last=max((r["day"] for r in coros),default=None)),
        enrichment={k:dict(Counter(a[k] for a in coros)) for k in ("summary","detail","laps")},
        available={k:sum(a.get(k) is not None for a in valid) for k in ("hr","pace","meters","seconds","gain","power")},
        readiness="provisional" if len(valid)<len(rows) else "observed" if valid else "empty",
        last_update=max((a["persisted_ms"] for a in coros),default=None),zone=quality.zone(db,ZONE).key)
    return dict(count=len(days),first=days[0] if days else None,last=days[-1] if days else None,
        partial=job["state"]!="verified_range" or truncated or any(not job.get("requested",["",""])[0]<=d<=job.get("requested",["",""])[1] for d in days),truncated=truncated,gaps=gaps,backfill=job["state"],**evidence,
        candidates=sum(r["candidate"] for r in rows),offset_min=int(datetime.now(quality.zone(db,ZONE)).utcoffset().total_seconds()/60))


def indicators(db,key):
    if not key:
        return {"load":None,"records":[]}
    latest=db.execute("SELECT short_load,long_load,load_ratio,source_day,created_ms FROM load_assessments JOIN request_ledger USING(owner,connection_id,request_id)"+
                      SCOPE+" ORDER BY source_day DESC,created_ms DESC LIMIT 1",key).fetchone()
    rows=db.execute("""SELECT distance_m,duration_s,achieved_day,l.created_ms FROM personal_records p
        JOIN request_ledger l USING(owner,connection_id,request_id) WHERE p.owner=? AND p.connection_id=?
        AND p.request_id=(SELECT request_id FROM personal_records JOIN request_ledger USING(owner,connection_id,request_id)
        WHERE owner=? AND connection_id=? ORDER BY request_ledger.created_ms DESC LIMIT 1) ORDER BY distance_m""",(*key,*key))
    return {"load":dict(latest) if latest else None,"records":[dict(row) for row in rows]}


def details(db,key,a):
    laps,samples=[],[]
    if key and a["source"]=="COROS":
        clause=SCOPE+" AND activity_id=? AND revision=?"
        args=(*key,a["id"],a["revision"])
        laps=[dict(x) for x in db.execute("SELECT extension,group_no,lap_no,source_distance,source_time,source_hr,source_pace,start_s,end_s,json_extract(extension,'$.seconds') AS seconds,json_extract(extension,'$.meters') AS meters FROM activity_laps"+clause+
                                        " ORDER BY group_no,coalesce(json_extract(extension,'$.ordinal'),lap_no)",args)]
        for lap in laps:
            extra=json.loads(lap.pop('extension'))
            lap.update(uncertain_total=extra.get('uncertain_total',False),step=extra.get('step','lap'),aggregate=extra.get('aggregate',False),pace=extra.get('pace'),
                       hr=lap['source_hr'] if extra.get('contract') and 0<(lap['source_hr'] or 0)<=300 else None)
        samples=[dict(x) for x in db.execute("SELECT offset_s,bpm FROM recovery_samples"+clause+" ORDER BY offset_s",args)]
    return dict(activity=a,laps=[l for l in laps if not l["aggregate"] and not l["uncertain_total"]],unresolved_groups=sum(l["uncertain_total"] for l in laps),totals=[l for l in laps if l["aggregate"]],recovery=samples,hr_kind="post_workout",unit="bpm",
                granularity="summary",missing="unavailable",lap_units="verified" if laps and all(l["seconds"] and l["meters"] is not None for l in laps) else "unverified")


class Projection:
    """Process-local disposable index, rebuilt once per committed data version."""
    def __init__(self):
        self.lock=RLock()
        self.version=None
        self.index=None

    def page(self,db,key,where="",args=(),limit=12,offset=0):
        with self.lock:
            version=(key,db.execute("SELECT seq FROM read_clock").fetchone()[0],quality.zone(db,ZONE).key)
            if self.version!=version:
                rows=unified(db,key)
                index=sqlite3.connect(":memory:",check_same_thread=False)
                index.executescript("""CREATE TABLE feed(id TEXT PRIMARY KEY, sport TEXT, day TEXT, start INTEGER, search TEXT);
                 CREATE INDEX newest ON feed(start DESC,id DESC);
                 CREATE INDEX by_sport ON feed(sport,start DESC,id DESC);
                 CREATE INDEX by_date ON feed(day,start DESC);""")
                index.executemany("INSERT INTO feed VALUES(?,?,?,?,?)",((a["id"],a["sport"],a["day"],a["start"],
                     " ".join(a[k] for k in ("title","source","sport","day")).casefold()) for a in rows))
                if self.index:
                    self.index.close()
                self.index=index
                self.rows={a["id"]:a for a in rows}
                self.version=version
            count=self.index.execute("SELECT count(*) FROM feed"+where,args).fetchone()[0]
            ids=self.index.execute("SELECT id FROM feed"+where+" ORDER BY start DESC,id DESC LIMIT ? OFFSET ?",(*args,limit,offset))
            return [self.rows[v[0]] for v in ids],count


def period(rows,anchor,mode,cv):
    if mode=="week":
        first=anchor-timedelta(days=anchor.weekday())
        end=first+timedelta(days=7)
    else:
        first=anchor.replace(day=1)
        end=(first+timedelta(days=32)).replace(day=1)
    selected=[r for r in rows if str(first)<=r["day"]<str(end)]
    days=[]
    j=cv["history"]
    for i in range((end-first).days):
        day=str(first+timedelta(days=i))
        items=[r for r in selected if r["day"]==day]
        state="unscanned"
        if any(lo<=day<=hi for lo,hi in j["scanned"]):
            state="no_record" if cv["zone"]=="Asia/Ho_Chi_Minh" else "partial"
        if any(lo<=day<=hi for lo,hi in j["failed"]+j["truncated"]):
            state="partial"
        if j["state"] in ("scanning","backfilling") and any(lo<=day<=hi for lo,hi in j["todo"]):
            state="pending"
        if items:
            state="unresolved" if any(a["candidate"] for a in items) else "recorded"
        days.append(dict(day=day,state=state,items=items))
    weeks={}
    for a in selected:
        d=date.fromisoformat(a["day"])
        weeks.setdefault(str(d-timedelta(days=d.weekday())),[]).append(a)
    return dict(first=str(first),last=str(end-timedelta(days=1)),days=days,totals=aggregate(selected),
                weeks={k:aggregate(v) for k,v in weeks.items()},coverage=cv,zone=cv["zone"])


def install(app,store):
    cache=Projection()
    prefix="/api/v1/activity"
    def scope(db):
        r=app.state.sync.current(db)
        db.row_factory=sqlite3.Row
        db.execute("BEGIN")
        return getattr(app.state,"archive_key",r.key if r else None)

    @app.post(prefix+"/item/{uid}/workout")
    def classify(uid:str,kind:str):
        with closing(store.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            r=app.state.sync.current(db)
            key=r.key if r else None
            db.row_factory=sqlite3.Row
            rows,_=cache.page(db,key," WHERE id=?",(uid,))
            if not rows:
                raise HTTPException(404,"activity")
            return workouts.classify(db,rows[0],key,kind or None)

    @app.get(prefix+"/version")
    def version():
        with closing(store.connect()) as db:
            key=scope(db)
            return {"version":fingerprint([key,db.execute("SELECT seq FROM read_clock").fetchone()[0],quality.zone(db,ZONE).key,str(datetime.now(quality.zone(db,ZONE)).date())])}

    @app.get(prefix+"/registry")
    def types():
        return registry()

    @app.get(prefix+"/calendar")
    @app.get(prefix+"/recap")
    def calendar(anchor:date|None=None,mode:str="week",sport:str=""):
        if mode not in ("week","month") or sport and sport not in TITLES or anchor and not 1900<=anchor.year<=2200:
            raise HTTPException(422,"filter")
        with closing(store.connect()) as db:
            key=scope(db)
            rows,_=cache.page(db,key,limit=-1)
            cv=coverage(db,key,rows)
            cv["pending"]=bool(key and db.execute("SELECT 1 FROM sync_jobs"+SCOPE+" AND status IN ('queued','running') AND priority<2",key).fetchone())
            payload=period([r for r in rows if not sport or sport==r["sport"]],anchor or datetime.now(quality.zone(db,ZONE)).date(),mode,cv)
            payload["load"]=indicators(db,key)["load"]
            today=datetime.now(quality.zone(db,ZONE)).date()
            payload["today"]=str(today)
            payload["week"]=aggregate([r for r in rows if str(today-timedelta(days=today.weekday()))<=r["day"]<=str(today)])
            payload["recent"]=rows[:3]
            if getattr(app.state,"demo_profiles",None):
                payload["demoProfiles"]=app.state.demo_profiles
            return payload

    @app.get(prefix+"/overview")
    @app.get(prefix+"/analytics")
    @app.get(prefix+"/coverage")
    @app.get(prefix+"/freshness")
    def overview(request:Request):
        with closing(store.connect()) as db:
            key=scope(db)
            path=request.url.path.rsplit("/",1)[-1]
            if path=="freshness":
                return app.state.sync.status()
            rows,_=cache.page(db,key,limit=-1)
            cv=coverage(db,key,rows)
            if path=="coverage":
                cv["metrics"]=quality.report(rows)
                cv["endpoints"]=quality.endpoint_report(db,key,rows)
                cv["unknown_codes"]=dict(Counter(a["code"] for a in rows
                    if a["source"]=="COROS" and a["sport"]=="other"))
                cv["essential_jobs"]=dict(db.execute("""SELECT status,count(*) FROM sync_jobs
                    WHERE owner=? AND connection_id=? AND priority=3 GROUP BY status""",key).fetchall()) if key else {}
                return cv
            stats=analytics(rows,datetime.now(quality.zone(db,ZONE)).date())
            if path=="analytics":
                return stats
            return dict(coverage=cv,analytics=stats,indicators=indicators(db,key),recent=rows[:5],
                        source_counts=Counter(a["source"] for a in rows))

    @app.get(prefix+"/quality")
    def audit(start:date|None=None,end:date|None=None,sport:str=""):
        if start and end and start>end or sport and sport not in TITLES:
            raise HTTPException(422,"range")
        with closing(store.connect()) as db:
            rows,_=cache.page(db,scope(db),limit=-1)
            rows=[a for a in rows if (not sport or sport==a["sport"]) and (not start or a["day"]>=str(start)) and (not end or a["day"]<=str(end))]
            return dict(metrics=quality.report(rows),operations={op:Counter(a[k] for a in rows if a['source']=='COROS')
                for op,k in [('queryActivitySummary','summary'),('queryActivityDetail','detail'),('queryActivityLapData','laps')]})

    @app.get(prefix+"/list")
    def feed(sport:str="",q:str=Query("",max_length=100),start:date|None=None,end:date|None=None,
             offset:int=Query(0,ge=0),limit:int=Query(12,ge=1,le=50)):
        if (start and end and end<start) or sport and sport not in TITLES:
            raise HTTPException(422,"invalid_filter")
        with closing(store.connect()) as db:
            key=scope(db)
            conditions=[]
            args=[]
            for clause,value in [("sport=?",sport),("day>=?",start),("day<=?",end),("instr(search,?)>0",q.casefold().strip())]:
                if value:
                    conditions.append(clause)
                    args.append(str(value))
            where=" WHERE "+" AND ".join(conditions) if conditions else ""
            rows,total=cache.page(db,key,where,args,limit,offset)
            return dict(items=rows,total=total,offset=offset,zone=quality.zone(db,ZONE).key)

    @app.get(prefix+"/item/{uid}")
    @app.get(prefix+"/item/{uid}/laps")
    @app.get(prefix+"/item/{uid}/recovery")
    def detail(uid:str,request:Request):
        with closing(store.connect()) as db:
            key=scope(db)
            matches,_=cache.page(db,key," WHERE id=?",(uid,))
            a=matches[0] if matches else None
            if not a:
                raise HTTPException(404,"activity")
            payload=details(db,key,a)
            part=request.url.path.rsplit("/",1)[-1]
            return payload[part] if part in ("laps","recovery") else payload

    @app.post(prefix+"/rendered")
    def rendered(ids:list[str],calculated_ms:int|None=None):
        if len(ids)>50:
            raise HTTPException(422,"limit")
        with closing(store.connect()) as db,db:
            key=scope(db)
            if key:
                ts=now()
                for aid in ids:
                    db.execute("""INSERT INTO read_timing(owner,connection_id,activity_id,revision,analytics_ms,rendered_ms)
                     SELECT owner,connection_id,activity_id,revision,?,? FROM activities WHERE owner=? AND connection_id=? AND activity_id=?
                     ON CONFLICT(owner,connection_id,activity_id,revision) DO UPDATE SET
                     rendered_ms=coalesce(rendered_ms,excluded.rendered_ms),analytics_ms=coalesce(analytics_ms,excluded.analytics_ms)""",
                     (calculated_ms if calculated_ms and ts-60000<=calculated_ms<=ts else None,ts,*key,aid))
        return {"ok":True}
