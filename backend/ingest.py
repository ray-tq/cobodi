"""Production ingestion. No generic RPC route. Parsers accept only explicit contracts."""
from datetime import date, datetime, timedelta, timezone
from types import MappingProxyType
from hashlib import sha256
import json
import math
import re
from uuid import uuid4

from .detail import detail
from foundation.typed import Scope, now
from backend.coros import TOOL, Failure

LIST, SUMMARY, DETAIL, LAP, LOAD, PR, HR = (
    TOOL,"queryActivitySummary","queryActivityDetail","queryActivityLapData",
    "queryEvoLab","queryPersonalRecords","queryHeartRateTimeSeries")
POLICY = MappingProxyType({LIST:"sync",SUMMARY:"sync",DETAIL:"enrich",LAP:"enrich",
          LOAD:"scheduled",PR:"scheduled",HR:"on_demand"})
WHERE = " WHERE owner=? AND connection_id=?"


def require(test):
    if not test:
        raise Failure("invalid_data")


from . import contract
number=contract.numeric
seconds=contract.clock


def epoch(value):
    require(type(value) is int and 10**9<=value<10**10)
    return value


def field(text,key):
    match = re.search(r'(?i)\b'+key+r'["\s:=\x60*]+([0-9]{1,32})(?![\w.])',text)
    require(match)
    return match[1]


def measures(text,sport,operation=None):
    out,units = {},{}
    def read(key,label,unit,scale=1):
        m = re.search(r"(?i)(?:^|[\n|•,;])\s*[* -]*(?:"+label+r")\s*[:=]\s*[* ]*(\d+(?:\.\d+)?)\s*("+unit+r")(?![\w/])",text)
        if m:
            out[key]=number(float(m[1])*scale)
            units[key]=m[2].lower()
    read("distance_m","distance","km",1000)
    if "distance_m" not in out:
        read("distance_m","distance","m")
    read("hr_bpm","(?:average |avg\\.? )?(?:heart rate|hr)","bpm")
    read("power_w","(?:average |avg\\.? )?power","W")
    read("gain_m","(?:total )?(?:elevation gain|ascent)","m")
    read("speed_m_s","(?:average |avg\\.? )?speed","km/h",1/3.6)
    if "speed_m_s" not in out:
        read("speed_m_s","(?:average |avg\\.? )?speed","m/s")
    read("gain_m","elevation gain / loss","m")
    if sport in (100,102):
        read("cadence_spm","(?:average |avg\\.? )?cadence","spm")
        m = re.search(r"(?im)(?:^|[|•,;])\s*(?:average |avg\.? )?pace\s*[:=]\s*(\d+:\d\d)\s*/km\b",text)
        if m:
            out["pace_s_km"]=seconds(m[1])
            units["pace_s_km"]="/km"
    for key,label in [("duration_s","duration"),("moving_s","moving time"),("workout_s","workout (?:time|duration)")]:
        m = re.search(r"(?im)(?:^|[|•,;])\s*"+label+r"\s*[:=]\s*((?:\d+:)?\d+:\d\d(?:\.\d+)?)(?=\s*(?:$|[|•,;]))",text)
        if m:
            if m[1].count(":")==1 and not (sport==100 and operation==SUMMARY and key=="workout_s"):
                continue
            out[key]=seconds(m[1])
            units[key]="h:m:s" if m[1].count(":")==2 else "m:s"
    out["units"]=json.dumps(units,sort_keys=True)
    return out


def records(text):
    parts = re.split(r"(?m)^\s*\d+[.)]\s+",text)[1:]
    if not parts and re.search(r"(?i)\b(?:0 records|no (?:sport )?records)\b",text):
        return []
    require(parts)
    result = []
    for block in parts:
        day = re.search(r"\d{4}-\d\d-\d\d",block.splitlines()[0])
        require(day)
        sport = int(field(block,"sportType"))
        start,end = [epoch(int(field(block,k))) for k in ("startTimestamp","endTimestamp")]
        require(end>=start)
        values = measures(block,sport)
        allowed = ("distance_m","duration_s","speed_m_s","pace_s_km")
        units = json.loads(values.pop("units"))
        values = {k:v for k,v in values.items() if k in allowed}
        if "distance_m" not in values:
            units["distance_state"] = "unverified" if re.search(r"(?i)\bdistance\s*[:=]",block) else "missing"
        result.append(dict(label=field(block,"labelId"),sport=sport,start_s=start,end_s=end,
            source_day=date.fromisoformat(day[0]).isoformat(),elapsed_s=end-start,
            units=json.dumps({k:v for k,v in units.items() if k in allowed or k == "distance_state"},sort_keys=True),
            **values))
    return result


def decode(result):
    require(isinstance(result,dict) and not result.get("isError"))
    data = result.get("structuredContent")
    if data is None:
        data = "\n".join(b["text"] for b in result.get("content",[]) if b.get("type")=="text")
        try:
            data = json.loads(data)
        except ValueError:
            pass
    require(data)
    return data


class Ingest(Scope):
    def add(self,table,**fields):
        cols = ",".join(fields)
        slots = ",".join("?" for _ in fields)
        self.db.execute(f"INSERT INTO {table}(owner,connection_id,{cols}) VALUES(?,?,{slots})",
                        (*self.key,*fields.values()))

    def activity(self,aid):
        row = self.one("SELECT label_id,sport,revision,start_s,end_s FROM activities"+WHERE+" AND activity_id=?",aid)
        require(row)
        return row

    def arguments(self,name,purpose,aid=None,day=None,limit=5):
        if not self.one("SELECT 1 FROM provider_connections"+WHERE+" AND active=1"):
            raise PermissionError("inactive")
        if name not in POLICY or POLICY[name]!=purpose:
            raise PermissionError("tool_denied")
        if name==LIST:
            require(type(limit) is int and 1<=limit<=20)
            if day is not None:
                require(type(day) is tuple and len(day)==2 and all(type(d) is date for d in day))
                require(0<=(day[1]-day[0]).days<7 and day[1]<=date.today() and day[0]>=date(2000,1,1))
                return dict(limit=limit,startDate=day[0].strftime("%Y%m%d"),endDate=day[1].strftime("%Y%m%d"))
            return dict(limit=limit)
        if name in (SUMMARY,DETAIL,LAP):
            label,sport,*_ = self.activity(aid)
            return dict(labelId=label,sportType=sport,**({"lapKind":"all"} if name==LAP else {}))
        if name==LOAD:
            return dict(section="trainingLoad",days=7)
        if name==PR:
            return dict(sport="run")
        require(type(day) is date and day<=date.today())
        return dict(startDate=day.strftime("%Y%m%d"),endDate=day.strftime("%Y%m%d"))

    def upsert(self,row,rid):
        label,sport = row["label"],row["sport"]
        old = self.one("SELECT activity_id,revision,digest,sport,start_s FROM activities"+WHERE+" AND label_id=?",label)
        digest = sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
        if old and old[2]==digest:
            return old[0]
        if old:
            # v7 previously serialized integral clocks as JSON integers. Compare
            # normalized values before consuming a revision and another read budget.
            fields=("distance_m","duration_s","elapsed_s","pace_s_km","speed_m_s","start_s","end_s","source_day","units")
            prior=self.one("SELECT "+",".join(fields)+" FROM activity_revisions"+WHERE+
                           " AND activity_id=? AND revision=?",old[0],old[1])
            if old[3]==sport and prior and tuple(prior)==tuple(row.get(k) for k in fields):
                return old[0]
        stamp = now()
        if old:
            require(old[3:]==(sport,row["start_s"]))
            aid,rev = old[0],old[1]+1
            self.db.execute("""UPDATE activities SET revision=?,digest=?,end_s=?,source_day=?,persisted_ms=?,
                updated_ms=?,summary_state='detected',detail_state='pending',analytics_state='pending',
                partial=1,enriched_ms=NULL,lap_state='pending',coaching_state='pending',analytics_ms=NULL,ui_ms=NULL WHERE owner=? AND connection_id=? AND activity_id=?""",
                (rev,digest,row["end_s"],row["source_day"],stamp,stamp,*self.key,aid))
        else:
            aid,rev = uuid4().hex,1
            self.add("activities",activity_id=aid,label_id=label,sport=sport,revision=rev,digest=digest,
                     detected_ms=stamp,persisted_ms=stamp,start_s=row["start_s"],end_s=row["end_s"],source_day=row["source_day"])
        self.add("activity_revisions",activity_id=aid,revision=rev,request_id=rid,digest=digest,
                 **{k:v for k,v in row.items() if k not in ("label","sport")})
        self.add("outbox",activity_id=aid,revision=rev,kind="detected")
        return aid

    def persist(self,name,data,rid,aid,day):
        def finding(reason):
            self.add("quality_findings",request_id=rid,reason=reason)
        if name==LIST:
            require(isinstance(data,str))
            rows = records(data)
            self.received=len(rows)
            if self.db.execute("PRAGMA user_version").fetchone()[0]>=7:
                for key,pat in (("duration","duration"),("hr","heart rate|hr"),("power","power")):
                    matches=re.findall(r"(?i)\b(?:"+pat+r")\s*:\s*([^|\n]+)",data)
                    clocks=sum(bool(re.fullmatch(r"\d+:\d{2}",v.strip())) for v in matches)
                    self.add("field_diagnostics",request_id=rid,field=key,
                             reason=f"labels={len(matches)},two_part={clocks},rows={len(rows)}")
            if any("distance_m" not in row or "duration_s" not in row for row in rows):
                finding("missing_or_unverified_measure")
            historical=getattr(self,"historical",False)
            if historical:
                require(all(str(day[0])<=r["source_day"]<=str(day[1]) for r in rows))
            ids=list(dict.fromkeys(self.upsert(r,rid) for r in rows))
            if historical:
                self.history_new=self.one("SELECT count(*) FROM activity_revisions"+WHERE+
                    " AND request_id=? AND revision=1",rid)[0]
                for ident in ids:
                    self.db.execute("UPDATE outbox SET delivered_ms=?"+WHERE+
                        " AND kind='detected' AND activity_id=? AND delivered_ms IS NULL",(now(),*self.key,ident))
            return ids
        if name in (SUMMARY,DETAIL,LAP):
            label,sport,rev,start,end = self.activity(aid)
            link = dict(activity_id=aid,revision=rev)
            if name!=LAP:
                samples,unparsed={},0
                if name==DETAIL:
                    if isinstance(data,dict):
                        require(data.get("labelId",label)==label and data.get("sportType",sport)==sport)
                    data,samples,unparsed=detail(data)
                require(isinstance(data,str))
                for key,expected in (("labelId",label),("sportType",str(sport))):
                    if re.search(r"(?i)\b"+key+r"\b",data):
                        require(field(data,key)==expected)
                vals = measures(data,sport,name)
                if name==SUMMARY:
                    units=json.loads(vals["units"])
                    units["summary_v2"]=contract.summary(data,sport)
                    vals["units"]=json.dumps(units,sort_keys=True)
                duration=vals.pop("duration_s",None)
                if duration is not None and "workout_s" not in vals:
                    vals["workout_s"]=duration
                    units=json.loads(vals["units"])
                    units["workout_s"]=units.pop("duration_s")
                    vals["units"]=json.dumps(units,sort_keys=True)
                require(len(vals)>1 or any(v is not None for v in samples.values()))
                vals["units"]=json.dumps({k:v for k,v in json.loads(vals["units"]).items() if k in vals or k=="summary_v2"},sort_keys=True)
                table = "activity_summaries" if name==SUMMARY else "activity_details"
                self.db.execute("DELETE FROM "+table+WHERE+" AND activity_id=? AND revision=?",(*self.key,aid,rev))
                if name==DETAIL:
                    vals.update(recovery_count=len(samples),recovery_end_bpm=samples[max(samples)] if samples else None,
                                unparsed_count=unparsed)
                self.add(table,**link,request_id=rid,**vals)
                for offset,bpm in samples.items():
                    self.add("recovery_samples",**link,offset_s=offset,bpm=bpm)
                if unparsed:
                    finding("detail_unmapped_lines_or_fields")
                state = "summary_state='persisted'" if name==SUMMARY else "detail_state='partial'"
                self.db.execute("UPDATE activities SET "+state+",updated_ms=?"+WHERE+" AND activity_id=?",(now(),*self.key,aid))
                finding("partial_field_coverage")
                return
            self.lap_stage="envelope"
            if isinstance(data,dict) and "data" in data and "lapGroups" not in data:
                require(data.get("labelId",label)==label and data.get("sportType",sport)==sport)
                data=data["data"]
            require(isinstance(data,dict) and data.get("labelId")==label and data.get("sportType")==sport)
            self.lap_stage="groups"
            groups=data["lapGroups"]
            require(isinstance(groups,list) and 0<len(groups)<=512)
            evidence=self.one("SELECT distance_m,pace_s_km FROM activity_summaries"+WHERE+" AND activity_id=? AND revision=?",aid,rev)
            verified=contract.running_contract(groups,sport,*(evidence or (None,None)))
            self.db.execute("DELETE FROM lap_groups"+WHERE+" AND activity_id=? AND revision=?",(*self.key,aid,rev))
            count=0
            unindexed=False
            for i,group in enumerate(groups):
                if isinstance(group,list):
                    group={"laps":group}
                require(isinstance(group,dict))
                if group.get("isTotal") is True or group.get("type") in ("total","summary"):
                    continue
                self.lap_stage="rows"
                require(isinstance(group.get("laps"),list))
                leaves=list(contract.flatten(group["laps"]))
                require(len(leaves)<=20000)
                self.add("lap_groups",**link,group_no=i,request_id=rid)
                last=start
                seen={}
                for ordinal,lap in enumerate(leaves):
                    require(isinstance(lap,dict))
                    if lap.get("isTotal") is True or lap.get("type") in ("total","summary"):
                        continue
                    self.lap_stage="index"
                    index=lap.get("lapIndex")
                    if isinstance(index,str) and re.fullmatch(r"\d{1,8}",index):
                        index=int(index)
                    if index is None or type(index) is int and index<0:
                        self.lap_stage="unindexed_or_aggregate"
                        unindexed=True
                        continue
                    require(type(index) is int and index>=0)
                    if index in seen:
                        self.lap_stage="conflicting_index"
                        require(seen[index]==lap)
                        continue
                    seen[index]=lap
                    count+=1
                    self.lap_stage="timestamp"
                    a,b = lap.get("startTimestamp"),lap.get("endTimestamp")
                    if a is not None or b is not None:
                        require(last<=epoch(a)<=epoch(b)<=end)
                        last=b
                    self.lap_stage="numeric"
                    extra = {k:number(lap[k]) for k in ("totalLength","avgPower","avgCadence","elevGain","swolf") if k in lap}
                    for key,unit,target,scale in [("distance","km","meters",1000),("distance","m","meters",1),("distance","cm","meters",.01),("time","s","seconds",1),("time","ms","seconds",.001)]:
                        if lap.get(key) is not None and lap.get(key+"Unit")==unit:
                            extra[target]=number(lap[key])*scale
                    extra.update(ordinal=ordinal,step=contract.step(lap),aggregate=verified and i==1,
                                 uncertain_total=not verified and group.get("type")==-1 and len(leaves)==1)
                    for k,v in [('groupType',group.get('type')),('mode',lap.get('mode'))]:
                        if type(v) is int:
                            extra[k]=v
                        elif isinstance(v,str) and re.fullmatch(r'-?[0-9]{1,8}',v):
                            extra[k]=v
                    if verified:
                        extra.update(meters=number(lap["distance"])/100,seconds=number(lap["time"]),contract="road-paired-v1")
                        pace=number(lap.get("avgPace"))
                        if pace and extra['meters'] and abs(1000*extra['seconds']/extra['meters']-pace)<=1:
                            extra['pace']=pace
                    elif sport in (100,102) and lap.get('paceUnit')=='s/km':
                        extra['pace']=number(lap.get('avgPace')) or None
                    self.add("activity_laps",**link,group_no=i,lap_no=index,start_s=a,end_s=b,
                        source_distance=number(lap.get("distance")),source_time=number(lap.get("time")),
                        source_hr=number(lap.get("avgHr")),source_pace=number(lap.get("avgPace")),extension=json.dumps(extra))
            require(count>0)
            if unindexed:
                finding("unindexed_lap_omitted")
            self.db.execute("UPDATE activities SET lap_state='partial',updated_ms=?"+WHERE+" AND activity_id=?",(now(),*self.key,aid))
            if not verified:
                finding("lap_source_units_unverified")
            return
        require(isinstance(data,str))
        from .indicators import assessment, personal, hourly
        if name==LOAD and data.startswith("Training Load Assessment"):
            for item in assessment(data):
                self.add("load_assessments",request_id=rid,**item)
            finding("provider_load_not_session_points")
            return
        if name==PR and data.lower().startswith("running personal records"):
            parsed=list(personal(data))
            require(parsed)
            for meters,unit,clock,stamp in parsed:
                self.add("personal_records",request_id=rid,distance_m=meters,distance_source=unit,
                         duration_s=seconds(clock),achieved_day=stamp)
            finding("timed_records_only")
            return
        if name==HR and data.startswith("Heart rate "):
            for item in hourly(data,day):
                self.add("daily_hr_slots",request_id=rid,**item)
            finding("daily_unit_unconfirmed")
            return
        if name==LOAD:
            rows = re.findall(r"(?im)^(\d{4}-\d\d-\d\d)\s+training load:\s*(\d+(?:\.\d+)?)\s*$",data)
            require(rows)
            for stamp,val in rows:
                self.add("training_snapshots",request_id=rid,source_day=date.fromisoformat(stamp).isoformat(),
                         load_points=number(float(val)))
        elif name==PR:
            rows = re.findall(r"(?im)^\s*(\d+(?:\.\d+)?)\s*(km|m)\s*[:|]\s*((?:\d+:)?\d+:\d\d)\s*$",data)
            require(rows)
            for val,unit,clock in rows:
                self.add("personal_records",request_id=rid,distance_m=number(float(val))*(1000 if unit.lower()=="km" else 1),
                         duration_s=seconds(clock))
        elif name==HR:
            rows = re.findall(r"(?im)^(\d{10})\s+(\d+|-)\s+bpm\s*$",data)
            if not rows:
                # Never invent UTC for a provider-local clock or fill absent slots.
                header = re.search(r"(?im)^(\d{4}-\d{2}-\d{2}) UTC([+-])(\d\d):(\d\d) bpm$",data)
                require(header and header[1]==day.isoformat())
                require(int(header[3])<=14 and int(header[4])<60)
                offset = timedelta(hours=int(header[3]),minutes=int(header[4]))
                tz = timezone(offset if header[2]=="+" else -offset)
                for hour,slots in re.findall(r"(?m)^(\d{2}):00[ |]+([0-9 /+,-]+)$",data):
                    tokens = re.split(r"[, ]+",slots.strip())
                    require(len(tokens)==60)
                    for minute,token in enumerate(tokens):
                        for part in token.split("/"):
                            match = re.fullmatch(r"(-|\d+)(?:\+(\d+))?",part)
                            require(match)
                            dt = datetime(day.year,day.month,day.day,int(hour),minute,int(match[2] or 0),tzinfo=tz)
                            rows.append((int(dt.timestamp()),match[1]))
            require(rows)
            self.add("series",request_id=rid,source_day=day.isoformat(),unit="bpm")
            for stamp,v in rows:
                require(abs((datetime.fromtimestamp(int(stamp),timezone.utc).date()-day).days)<=1)
                self.add("samples",request_id=rid,at_s=epoch(int(stamp)),hr_bpm=None if v=="-" else int(v))
        else:
            raise PermissionError("tool_denied")

    def fetch(self,send,name,purpose,aid=None,day=None,limit=5):
        args = self.arguments(name,purpose,aid,day,limit)
        revision = self.activity(aid)[2] if name in (SUMMARY,DETAIL,LAP) else None
        rid = uuid4().hex
        started = now()
        with self.db:
            self.add("request_ledger",request_id=rid,method=name,status="started",created_ms=started)
        result = None
        self.lap_stage="response"
        try:
            result = send(name,args)
            data = decode(result)
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                require(self.arguments(name,purpose,aid,day,limit)==args)
                if revision is not None:
                    require(self.activity(aid)[2]==revision)
                if name==LIST:
                    require(isinstance(data,str) and len(records(data))<=limit)
                saved = self.persist(name,data,rid,aid,day)
                self.end(rid,"stored",started,result)
                return saved
        except Exception as exc:
            with self.db:
                self.end(rid,"failed",started,result)
                self.add("quality_findings",request_id=rid,reason=str(exc) if isinstance(exc,Failure) and str(exc) in ("recovery_span","recovery_value","recovery_shape","recovery_unit","recovery_depth") else "request_or_schema_failure")
                if name==LAP and result is not None and self.db.execute("PRAGMA user_version").fetchone()[0]>=7:
                    self.add("field_diagnostics",request_id=rid,field="lap",reason=self.lap_stage)
                    self.db.execute("UPDATE activities SET lap_state='failed'"+WHERE+
                        " AND activity_id=? AND revision=? AND lap_state='pending'",(*self.key,aid,revision))
                if name in (SUMMARY,DETAIL):
                    state = "detail_state" if name==DETAIL else "summary_state"
                    self.db.execute("UPDATE activities SET "+state+"='failed',updated_ms=?"+WHERE+
                        " AND activity_id=? AND revision=? AND "+state+" IN ('detected','pending')",
                        (now(),*self.key,aid,revision))
            raise Failure("request_or_schema_failure") from None

    def end(self,rid,status,started,result):
        size = len(json.dumps(result,ensure_ascii=False).encode()) if isinstance(result,dict) else None
        self.db.execute("UPDATE request_ledger SET status=?,bytes=?,latency_ms=?,updated_ms=?"+WHERE+
                        " AND request_id=?",(status,size,max(0,now()-started),now(),*self.key,rid))
