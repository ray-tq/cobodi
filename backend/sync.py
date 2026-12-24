"""Single local backend. No tool names or owner IDs accepted from the browser."""
from contextlib import closing
from datetime import date, timedelta
from email.utils import parsedate_to_datetime
from threading import Event
from uuid import uuid4
from hashlib import sha256
from threading import Lock
import json
import os
import random
import time
import httpx
from fastapi import HTTPException, Request
from . import history
from .registry import ZONE
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from .coros import ActivityReader, Failure, granted, RESOURCE, ISSUER
from .ingest import Ingest, LIST, SUMMARY, DETAIL, LAP, HR, POLICY, WHERE
from foundation.typed import now

HASHES = {LIST:"2b53706a4ca0",SUMMARY:"54dc05d1e239",DETAIL:"269fc7d5a3f1",LAP:"1da1d7592ef8"}
STAGES = ("AVAILABLE","AUTHORIZED","IMPLEMENTED","MOCK_TESTED","LIVE_VALIDATED","ENABLED")
LIFECYCLE = {n:STAGES[:6 if n in HASHES else 5 if n!=HR else 4] for n in POLICY}
MIN = 60000
DAY = 1440*MIN
OWNER = "local"


def retry_ms(value):
    try:
        return max(1000,int(value)*1000)
    except (TypeError,ValueError):
        try:
            return max(1000,int(parsedate_to_datetime(value).timestamp()*1000)-now())
        except (TypeError,ValueError,OverflowError):
            return MIN


class Session(ActivityReader):
    """Collect actual request metadata without retaining response bodies in the ledger."""
    def __init__(self,service,repo,job,priority):
        super().__init__(service.conn.http,service.store.path.parent)
        self.service,self.repo,self.job,self.priority=service,repo,job,priority
        self.error=None
        self.delay=0
        self.active=None
        self.expected=None
        self.partial=False
        self.found=0
        self.list_ok=False
        self.full=False
        self.target=None
        self.rpc_id=12

    def before(self,req):
        self.flush()
        self.service.guard(self.repo)
        if str(req.url)==RESOURCE:
            body=json.loads(req.content)
            method=body["method"]
            if method=="tools/call":
                method=body["params"]["name"]
                if method not in HASHES or body["params"]!=self.expected:
                    raise PermissionError("denied")
            elif method not in ("initialize","notifications/initialized","tools/list"):
                raise PermissionError("denied")
        elif str(req.url)==ISSUER+"/oauth2/token":
            method="oauth_refresh"
        else:
            raise PermissionError("denied")
        self.active=[method,time.monotonic(),None]

    def after(self,response):
        self.active[2]=response
        if response.status_code==429:
            self.delay=retry_ms(response.headers.get("retry-after"))
            self.error="rate_limited"
        elif response.status_code in (401,403):
            self.error="auth"

    def flush(self):
        if not self.active:
            return
        method,start,r=self.active
        self.active=None
        code=r.status_code if r is not None else None
        if r is None:
            self.error="offline"
        fields=(code,r.num_bytes_downloaded if r is not None else None,
                round((time.monotonic()-start)*1000),self.priority,self.delay or None)
        with self.repo.db:
            if method in HASHES:
                self.repo.db.execute("""UPDATE request_ledger SET http=?,bytes=?,latency_ms=?,priority=?,retry_after_ms=?
                    WHERE rowid=(SELECT max(rowid) FROM request_ledger"""+WHERE+" AND method=?)",
                    (*fields,*self.repo.key,method))
            else:
                self.repo.add("request_ledger",request_id=uuid4().hex,method=method,
                    status="received" if code in (200,202) else "failed",http=code,bytes=fields[1],
                    latency_ms=fields[2],priority=self.priority,retry_after_ms=fields[4])

    def run(self):
        conn=self.service.conn
        original=self.client.event_hooks
        self.client.event_hooks={"request":[self.before],"response":[self.after]}
        try:
            data=self.service.guard(self.repo)
            granted({"scope":" ".join(data["granted"])},None)
            if data["expires"]<=time.time()+60:
                conn.refresh_only()
                self.flush()
                data=self.service.guard(self.repo)
            self.read_one(data["access"])
            if not self.error:
                conn.error=""
        except httpx.TransportError:
            self.error=self.error or "offline"
        except Failure as exc:
            self.error=self.error or ("auth" if str(exc) in ("reauthorize","unauthorized","forbidden","unexpected_scope") else "failed")
        finally:
            self.client.event_hooks=original
            self.flush()

    def _invoke(self,send,name,arguments):
        self.flush()
        repo=self.repo
        def rpc(tool,args):
            meta=self.discovery["tools"].get(tool,{})
            if not self.discovery["complete"] or not meta.get("read_only_hint") or not meta["schema_sha256"].startswith(HASHES[tool]):
                raise Failure("schema")
            self.expected=dict(name=tool,arguments=args)
            self.rpc_id+=1
            return send("tools/call",self.expected,self.rpc_id)
        def fetch(tool,aid=None,window=None):
            try:
                return repo.fetch(rpc,tool,POLICY[tool],aid,day=window,limit=self.service.limit)
            finally:
                self.flush()

        if self.priority==2:
            repo.historical=True
            ids=fetch(LIST,window=self.window)
            pending=[aid for aid in ids if repo.one("SELECT summary_state FROM activities"+WHERE+" AND activity_id=?",aid)[0]=="detected"]
            self.history_pending=pending
            self.history_unique=len(ids)
            self.history_new=repo.history_new
            if pending:
                aid=max(pending,key=lambda a:repo.activity(a)[4])
                self.target=aid
            self.list_ok=True
            self.full=repo.received>=self.service.limit
            self.found=len(ids)
            if not self.target:
                return {}
        elif self.priority==3:
            key=repo.one("SELECT job_key FROM sync_jobs"+WHERE+" AND job_id=?",self.job)[0]
            _,aid,rev=key.split("/")
            if str(repo.activity(aid)[2])!=rev:
                return {}
            self.target=aid
        else:
            before=dict(repo.db.execute("SELECT activity_id,revision FROM activities"+WHERE,repo.key))
            ids=fetch(LIST)
            self.list_ok=True
            self.full=repo.received>=self.service.limit
            if self.full:
                end=date.today()
                for lo,hi in ((end-timedelta(days=2),end),(end-timedelta(days=6),end-timedelta(days=3))):
                    key=f"split/{lo}/{hi}"
                    with repo.db:
                        repo.db.execute("""INSERT OR IGNORE INTO sync_checkpoints(owner,connection_id,kind,coverage)
                            VALUES(?,?,?,'POTENTIALLY_TRUNCATED')""",(*repo.key,key))
                    if self.priority!=0 and self.service.spent(repo)>=self.service.budget:
                        continue
                    if repo.one("SELECT coverage FROM sync_checkpoints"+WHERE+" AND kind=?",key)[0]=="observed":
                        continue
                    try:
                        extra=fetch(LIST,window=(lo,hi))
                        ids=list(dict.fromkeys(ids+extra))
                        if repo.received<self.service.limit:
                            with repo.db:
                                repo.db.execute("UPDATE sync_checkpoints SET coverage='observed',last_success_ms=?"+WHERE+" AND kind=?",(now(),*repo.key,key))
                    except Failure:
                        self.partial=True
                        break
            self.partial=self.full
            self.found=sum(a not in before for a in ids)
            changed=[a for a in ids if before.get(a)!=repo.activity(a)[2]]
            for aid in changed:
                _,sport,rev,_,end=repo.activity(aid)
                self.service.queue_enrichment(repo,aid,rev)
                with repo.db:
                    repo.db.execute("""UPDATE sync_control SET expected_ms=NULL,fast_index=0"""+WHERE+
                        " AND expected_sport=? AND abs(expected_ms-?)<=?",(*repo.key,sport,end*1000,30*MIN))
            return {}
        for tool in (SUMMARY,DETAIL,LAP):
            if self.priority==3:
                done=repo.one("SELECT summary_state,detail_state,lap_state FROM activities"+WHERE+" AND activity_id=?",self.target)
                if done[(SUMMARY,DETAIL,LAP).index(tool)] in ("persisted","partial","complete"):
                    continue
            if self.priority==2:
                # No extra session and no automatic replay of a committed LIST.
                if (self.service.spent(repo)>=self.service.budget or
                    repo.one("SELECT 1 FROM sync_jobs"+WHERE+" AND priority IN (0,1) AND status='queued' AND next_ms<=?",now()) or
                    history.load(repo.db,repo.key)["state"] not in ("scanning","backfilling")):
                    self.partial=True
                    break
            if self.service.spent(repo)>=self.service.budget:
                self.error="budget"
                break
            try:
                fetch(tool,self.target)
            except Failure:
                self.partial=True
                if self.error:
                    break
        if not self.partial and not self.error:
            with repo.db:
                repo.db.execute("UPDATE activities SET enriched_ms=?"+WHERE+" AND activity_id=?",
                                (now(),*repo.key,self.target))
        return {}


class Sync:
    def __init__(self,store,conn):
        self.store,self.conn=store,conn
        self.stop=Event()
        self.wake=Event()
        self.manual_lock=Lock()
        self.worker=uuid4().hex
        self.budget=max(1,int(os.getenv("COACHBODI_BG_READS","48")))
        self.interval=max(1,int(os.getenv("COACHBODI_ACTIVE_MIN","5")))*MIN
        self.fast=sorted({int(v)*MIN for v in os.getenv("COACHBODI_FAST_MIN","2,5,10,20").split(",") if int(v)>0})
        self.cooldown=max(1,int(os.getenv("COACHBODI_COOLDOWN_S","15")))*1000
        self.limit=20
        self.transport=Session
        self.paused=False

    def guard(self,repo):
        data=self.conn.vault.read()
        if (self.paused or not data.get("verified") or data.get("connection_id")!=repo.key[1]
                or not repo.one("SELECT 1 FROM provider_connections"+WHERE+" AND active=1")):
            raise Failure("reauthorize")
        return data

    def bind(self):
        # New authorization grants are never matched by name, email or activity ID.
        with self.conn.lock, closing(self.store.connect()) as db, db:
            data=self.conn.vault.read()
            cid=data.get("connection_id") if data.get("verified") else None
            db.execute("BEGIN IMMEDIATE")
            db.execute("""UPDATE provider_connections SET active=0,generation=generation+1
                WHERE owner=? AND active=1 AND connection_id<>?""",(OWNER,cid or ""))
            db.execute("""UPDATE sync_jobs SET status='failed',reason='disconnected',outcome='disconnected',
                updated_ms=? WHERE owner=? AND connection_id<>? AND status IN ('queued','running')""",
                (now(),OWNER,cid or ""))
            if cid:
                db.execute("INSERT OR IGNORE INTO provider_connections(owner,connection_id) VALUES(?,?)",(OWNER,cid))
                db.execute("INSERT OR IGNORE INTO sync_control(owner,connection_id) VALUES(?,?)",(OWNER,cid))
                if not self.conn.error:
                    db.execute("UPDATE sync_control SET last_error=NULL,next_ms=0 WHERE owner=? AND connection_id=? AND last_error='auth'",(OWNER,cid))
        self.wake.set()

    def current(self,db):
        data=self.conn.vault.read()
        if self.paused or not data.get("verified") or not data.get("connection_id"):
            return None
        try:
            return Ingest(db,OWNER,data["connection_id"])
        except PermissionError:
            return None

    def auto(self,db):
        pref=db.execute("SELECT auto FROM display_settings WHERE owner=?",(OWNER,)).fetchone()
        return bool(pref[0]) if pref else True

    def budget_status(self,r):
        ts=now()
        stamps=[t for t, in r.db.execute("SELECT created_ms FROM request_ledger"+WHERE+
            " AND priority>0 AND method LIKE 'query%' AND created_ms>=? ORDER BY created_ms",
            (*r.key,ts-DAY))]
        # Inclusive lower bound. More than budget can be present after expected events.
        return len(stamps),stamps[-self.budget]+DAY+1 if 0<self.budget<=len(stamps) else None

    def spent(self,r):
        return self.budget_status(r)[0]

    def control(self,r):
        cursor=r.db.execute("SELECT * FROM sync_control"+WHERE,r.key)
        return dict(zip([d[0] for d in cursor.description],cursor.fetchone()))

    def set_expected(self,repo,when_ms,sport):
        # Internal hook only. No estimated completion is invented without a schedule.
        with repo.db:
            repo.db.execute("UPDATE sync_control SET expected_ms=?,expected_sport=?,fast_index=0"+WHERE,
                            (when_ms,sport,*repo.key))
        self.wake.set()

    def manual(self,key=None):
        if key is not None and not 1<=len(key)<=128:
            raise HTTPException(400,"idempotency")
        with self.manual_lock,closing(self.store.connect()) as db:
            r=self.current(db)
            if not key or not r:
                return self.trigger(True)
            kind="manual:"+sha256(key.encode()).hexdigest()
            old=r.one("SELECT coverage FROM sync_checkpoints"+WHERE+" AND kind=?",kind)
            if old:
                return self.status(old[0])
            result=self.trigger(True)
            if result.get("job_id") and r.one("SELECT 1 FROM sync_jobs"+WHERE+" AND job_id=?",result["job_id"]):
                with db:
                    r.add("sync_checkpoints",kind=kind,coverage=result["job_id"])
            return result

    def trigger(self,manual=False,online=False):
        with closing(self.store.connect()) as db:
            r=self.current(db)
            if not r:
                return self.status()
            ts=now()
            c=self.control(r)
            with db:
                db.execute("UPDATE sync_control SET foreground_ms=?"+WHERE,(ts,*r.key))
            if manual:
                if c["last_error"]=="auth":
                    return self.status()
                last=r.one("SELECT job_id,updated_ms FROM sync_jobs"+WHERE+
                           " AND job_key='recent' ORDER BY rowid DESC LIMIT 1")
                if last and ts-last[1]<self.cooldown and not r.one("SELECT 1 FROM sync_jobs"+WHERE+
                        " AND job_key='recent' AND status='queued'"):
                    return self.status(last[0])
                job=r.enqueue("recent",0,"manual")
                with db:
                    db.execute("UPDATE sync_jobs SET next_ms=?"+WHERE+" AND job_id=?",(c["blocked_ms"],*r.key,job))
            else:
                job=None
                if (online and c["last_error"]=="offline") or (
                    ts-(c["last_ok_ms"] or 0)>=self.interval and not c["failures"] and
                    (ts-c["foreground_ms"]>2*MIN or c["next_ms"]<=ts)):

                    with db:
                        db.execute("UPDATE sync_control SET next_ms=0"+WHERE,r.key)
            self.wake.set()
            return self.status(job)

    def status(self,job=None):
        with closing(self.store.connect()) as db:
            r=self.current(db)
            if not r:
                state="auth" if self.conn.vault.read() else "disconnected"
                return dict(state=state,auto=False,found=0,connected=False,job_id=None)
            c=self.control(r)
            row=r.one("SELECT job_id,status,outcome,found,reason,updated_ms FROM sync_jobs"+WHERE+
                      (" AND job_id=?" if job else " AND job_key='recent' ORDER BY rowid DESC LIMIT 1"),
                      *((job,) if job else ()))
            if job and not row:
                raise HTTPException(404,"job")
            state="idle"
            reason=c["last_error"]
            if row:
                state={"queued":"checking","running":"syncing"}.get(row[1],row[2] or "failed")
                reason=row[4] or reason
            pending=r.one("SELECT count(*) FROM sync_jobs"+WHERE+
                          " AND priority=3 AND status IN ('queued','running')")[0]
            incomplete=r.one("""SELECT count(*) FROM sync_jobs"""+WHERE+
                " AND priority=3 AND (status='failed' OR outcome='partial')")[0]
            if not job and state in ("completed","no_new") and (pending or incomplete):
                state="partial"
                reason="enrichment_pending" if pending else "enrichment_failed"
            if state=="rate_limited" and c["blocked_ms"]<=now():
                state="idle"
                reason=None
            if c["last_error"] in ("offline","failed") and state not in ("checking","syncing"):
                state=c["last_error"]
            if c["blocked_ms"]>now():
                state="rate_limited"
            elif c["last_error"]=="auth":
                state="auth"
            checkpoint=r.one("SELECT coverage FROM sync_checkpoints"+WHERE+" AND kind='recent'")
            return dict(job_id=row[0] if row else None,state=state,auto=state!="auth" and self.auto(db),
                        execution=row[1] if row else "idle",coverage=checkpoint[0] if checkpoint else "unknown",
                        enrichment_pending=pending,enrichment_incomplete=incomplete,
                        analytics="on_read",
                        connected=state!="auth",last_success=c["last_ok_ms"],found=row[3] if row else 0,
                        pending=pending,reason=reason,next_ms=c["blocked_ms"] if c["blocked_ms"]>now() else c["next_ms"])

    def queue_enrichment(self,r,aid,rev):
        key=f"enrich/{aid}/{rev}"
        with r.db:
            r.db.execute("BEGIN IMMEDIATE")
            if not r.one("SELECT 1 FROM sync_jobs"+WHERE+" AND job_key=?",key):
                r.add("sync_jobs",job_id=uuid4().hex,job_key=key,priority=3,trigger_kind="enrich",status="queued")
            r.db.execute("UPDATE outbox SET delivered_ms=?"+WHERE+
                         " AND activity_id=? AND revision=? AND kind='detected'",(now(),*r.key,aid,rev))

    def schedule(self,r,c,ts):
        if c["blocked_ms"]>ts or c["last_error"]=="auth":
            return
        fast=c["expected_ms"]
        due=[i for i,v in enumerate(self.fast) if fast and fast+v<=ts and i>=c["fast_index"]]
        reconcile=ts-c["last_reconcile_ms"]>=DAY
        if c["failures"] and ts<c["next_ms"]:
            return
        if self.spent(r)>=self.budget and not due:
            with r.db:
                if c["next_ms"]<=ts:
                    r.db.execute("UPDATE sync_control SET next_ms=?"+WHERE,(ts+30*MIN,*r.key))
            return
        if due or ts>=c["next_ms"] or reconcile:
            reason="expected" if due else "reconcile" if reconcile else "adaptive"
            r.enqueue("recent",1,reason)
            if due:
                with r.db:
                    r.db.execute("UPDATE sync_control SET fast_index=?"+WHERE,(max(due)+1,*r.key))

    def tick(self):
        with closing(self.store.connect()) as db:
            r=self.current(db)
            if not r:
                return
            ts=now()
            c=self.control(r)
            if c["blocked_ms"]>ts or c["last_error"]=="auth":
                return
            # Resume committed revisions after interruption between upsert and enqueue.
            for aid,rev in db.execute("""SELECT o.activity_id,o.revision FROM outbox o WHERE o.owner=? AND o.connection_id=? AND o.kind='detected'
                AND o.delivered_ms IS NULL AND o.created_ms>=(SELECT min(created_ms) FROM sync_jobs j WHERE j.owner=o.owner AND j.connection_id=o.connection_id AND j.job_key='recent') LIMIT 20""",r.key).fetchall():
                self.queue_enrichment(r,aid,rev)
            enabled=self.auto(db)
            if enabled:
                self.schedule(r,c,ts)
            # Reserve a turn for historical discovery after an hour of essential work.
            j=history.load(db,r.key)
            if (j.get("continuous") and j["state"] in ("scanning","backfilling")
                    and ts-j.get("checkpoint",0)>=3600000 and self.spent(r)<self.budget
                    and not r.one("SELECT 1 FROM sync_jobs"+WHERE+
                        " AND (status='running' OR (status='queued' AND next_ms<=? AND (priority<2 OR trigger_kind='selected')))",ts)):
                history.idle(self,r)
                if history.load(db,r.key)["calls"]!=j["calls"]:
                    return
            claim=r.claim(self.worker,ts,enabled)
            if not claim:
                history.idle(self,r)
                return
            job,fence=claim
            priority,trigger=r.one("SELECT priority,trigger_kind FROM sync_jobs"+WHERE+" AND job_id=?",job)
            if priority==2 or (priority>0 and trigger!="expected" and self.spent(r)>=self.budget):
                with db:
                    db.execute("""UPDATE sync_jobs SET status='queued',next_ms=?,reason=?"""+WHERE+" AND job_id=? AND fence=?",
                               (ts+30*MIN,"adapter_disabled" if priority==2 else "budget",*r.key,job,fence))
                return
            with db:
                db.execute("""UPDATE sync_jobs SET run_generation=(SELECT generation FROM provider_connections
                    WHERE owner=? AND connection_id=?),lease_until_ms=?"""+WHERE+" AND job_id=? AND fence=?",
                    (*r.key,ts+180000,*r.key,job,fence))
            session=self.transport(self,r,job,priority)
            with self.conn.lock:
                self.guard(r)
                try:
                    session.run()
                except Exception:
                    session.error=session.error or "failed"
                if self.paused:
                    return
                self.guard(r)
                self.complete(r,job,fence,priority,trigger,session)

    def complete(self,r,job,fence,priority,trigger,s):
        ts=now()
        c=self.control(r)
        error=s.error
        state=error or ("partial" if s.partial else "completed" if s.found else "no_new")
        count=c["failures"]+1 if error else 0
        idle=0 if s.found else min(c["idle_count"]+1,4)
        active=ts-c["foreground_ms"]<2*MIN
        delay=self.interval if active else min(120,30*2**max(0,idle-1))*MIN
        if error:
            delay=max(s.delay,min(120*MIN,30000*2**min(count,8))+random.randint(0,10000))
        with r.db:
            r.db.execute("BEGIN IMMEDIATE")
            if not r.db.execute("""UPDATE sync_jobs SET status=?,outcome=?,reason=?,found=?,updated_ms=?"""+WHERE+
                """ AND job_id=? AND fence=? AND lease_owner=? AND status='running' AND lease_until_ms>?
                AND run_generation=(SELECT generation FROM provider_connections WHERE owner=? AND connection_id=? AND active=1)""",
                ("failed" if error else "done",state,error or ("truncated" if s.full else "incomplete" if s.partial else None),
                 s.found,ts,*r.key,job,fence,self.worker,ts,*r.key)).rowcount:
                raise PermissionError("stale")
            if priority!=3 or error:
                r.db.execute("""UPDATE sync_control SET next_ms=?,blocked_ms=?,failures=?,last_error=?,idle_count=?,
                    last_ok_ms=COALESCE(?,last_ok_ms),last_reconcile_ms=COALESCE(?,last_reconcile_ms)"""+WHERE,
                    (ts+delay,ts+s.delay if s.delay else 0,count,error,idle,
                     ts if s.list_ok and not s.full else None,ts if s.list_ok and (trigger=="reconcile" or ts-c["last_reconcile_ms"]>=DAY) else None,*r.key))
            if s.list_ok:
                r.db.execute("""INSERT INTO sync_checkpoints(owner,connection_id,kind,last_success_ms,coverage,next_ms)
                    VALUES(?,?,'recent',?,?,?) ON CONFLICT(owner,connection_id,kind) DO UPDATE SET
                    coverage=excluded.coverage,last_success_ms=coalesce(excluded.last_success_ms,last_success_ms),
                    next_ms=excluded.next_ms,updated_ms=excluded.updated_ms""",
                    (*r.key,None if s.full else ts,"POTENTIALLY_TRUNCATED" if s.full else "observed",ts+delay))
        if priority==3 and error in ("offline","rate_limited","budget"):
            with r.db:
                r.db.execute("UPDATE sync_jobs SET status='queued',next_ms=?"+WHERE+" AND job_id=? AND attempts<4",
                             (ts+delay,*r.key,job))
        self.wake.set()

    def loop(self):
        while not self.stop.is_set():
            self.wake.clear()
            try:
                with self.protection.lock:
                    self.tick()
                    try:
                        self.protection.automatic()
                    except Exception:
                        self.protection.failed=True
            except Exception:
                import logging
                logging.getLogger(__name__).warning("sync worker interrupted; pending lease will be reclaimed")
            self.wake.wait(15)


def install(app,store,conn):
    sync=app.state.sync=Sync(store,conn)
    history.install(app,sync)

    @app.get("/api/v1/sync/center")
    def center():
        from .quality import zone
        data=sync.status()
        with closing(store.connect()) as db:
            r=sync.current(db)
            used,release=sync.budget_status(r) if r else (0,None)
            data.update(zone=zone(db,ZONE).key,budget=sync.budget,spent=used,budget_release=release,
                        enabled=sync.auto(db),errors=[])
            if r:
                control=sync.control(r)
                job=history.load(db,r.key)
                constraints=[release or 0,control["blocked_ms"],job.get("lease",0),job.get("due",0)]
                if job.get("continuous") and job["calls"]>=job["cap"]:
                    constraints.append(job["renew_ms"])
                if job["state"] in ("scanning","backfilling") and control["last_error"]!="auth":
                    data["history_after"]=max(constraints)
                data["errors"]=[dict(method=m,http=h,at=t) for m,h,t in db.execute(
                    "SELECT method,http,created_ms FROM request_ledger"+WHERE+" AND status='failed' ORDER BY rowid DESC LIMIT 5",r.key)]
        return data

    @app.post("/api/v1/sync/options")
    def options(zone:str|None=None,auto:bool|None=None):
        if zone is None and auto is None:
            raise HTTPException(422,"options")
        if zone is not None:
            try:
                ZoneInfo(zone)
            except (ValueError,ZoneInfoNotFoundError,OSError):
                raise HTTPException(422,"zone") from None
        with closing(store.connect()) as db,db:
            db.execute("INSERT OR IGNORE INTO display_settings(owner,zone) VALUES(?,?)",(OWNER,ZONE.key))
            db.execute("UPDATE display_settings SET zone=coalesce(?,zone),auto=coalesce(?,auto) WHERE owner=?",(zone,auto,OWNER))
        sync.wake.set()
        return center()

    @app.get("/api/v1/sync/status")
    def status(job_id:str|None=None):
        return sync.status(job_id)

    @app.post("/api/v1/sync/recent",status_code=202)
    def recent(request:Request):
        return sync.manual(request.headers.get("Idempotency-Key"))

    @app.post("/api/v1/sync/prioritize/{aid}")
    def prioritize(aid:str):
        # Reorder existing essential work only. Never create a tool request
        # on navigation, bypass retry delays or change budget accounting.
        with closing(store.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            r=sync.current(db)
            if not r:
                raise HTTPException(409,"connection")
            row=r.one("SELECT revision FROM activities"+WHERE+" AND activity_id=?",aid)
            if not row:
                raise HTTPException(404,"activity")
            changed=db.execute("UPDATE sync_jobs SET trigger_kind='selected'"+WHERE+
                " AND job_key=? AND priority=3 AND status='queued'",(*r.key,f"enrich/{aid}/{row[0]}")).rowcount
        if changed:
            sync.wake.set()
        return {"promoted":bool(changed)}

    @app.post("/api/v1/sync/foreground")
    def foreground(online:bool=False):
        return sync.trigger(online=online)

    @app.post("/api/v1/sync/visible")
    def visible(job_id:str):
        with closing(store.connect()) as db,db:
            r=sync.current(db)
            if r:
                row=r.one("SELECT created_ms,updated_ms FROM sync_jobs"+WHERE+
                          " AND job_id=? AND job_key='recent' AND status='done' AND found>0",job_id)
                if row:
                    db.execute("UPDATE activities SET ui_ms=?"+WHERE+
                               " AND ui_ms IS NULL AND detected_ms BETWEEN ? AND ?",(now(),*r.key,*row))
        return {"ok":True}
    return sync
