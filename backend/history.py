"""One bounded date slice per idle tick, with durable pre-debit and lease."""
from contextlib import closing
from datetime import date,timedelta
import json
from uuid import uuid4
from fastapi import HTTPException
from foundation.typed import now
from .ingest import WHERE


def load(db,key):
    row=key and db.execute("""SELECT body FROM history_jobs JOIN provider_connections
      USING(owner,connection_id,generation) WHERE owner=? AND connection_id=? AND active=1""",key).fetchone()
    return json.loads(row[0]) if row else dict(state="not_started",todo=[],scanned=[],failed=[],truncated=[],calls=0)


def save(db,key,j):
    db.execute("""INSERT OR REPLACE INTO history_jobs SELECT owner,connection_id,generation,?
        FROM provider_connections WHERE owner=? AND connection_id=? AND active=1""",(json.dumps(j),*key))


def start(first,last,cap):
    if not (date(2000,1,1)<=first<=last<=date.today() and (last-first).days<366 and 1<=cap<=12):
        raise HTTPException(422,"range")
    j=load(None,None)
    j.update(state="scanning",requested=[str(first),str(last)],cap=cap,lease=0,retry=0)
    while last>=first:
        lo=max(first,last-timedelta(days=6))
        j["todo"].append([str(lo),str(last)])
        last=lo-timedelta(days=1)
    return j


def uncovered(windows, scanned):
    """Subtract verified inclusive days, even when partition boundaries changed."""
    result=[]
    for lo,hi in windows:
        end=date.fromisoformat(hi)
        first=date.fromisoformat(lo)
        while end>=first:
            if any(a<=str(end)<=b for a,b in scanned):
                end-=timedelta(days=1)
                continue
            last=end
            while end>=first and not any(a<=str(end)<=b for a,b in scanned):
                end-=timedelta(days=1)
            result.append([str(end+timedelta(days=1)),str(last)])
    return result


def advance(j,full,error,delay):
    lo,hi=j["todo"][0]
    j.update(lease=0,checkpoint=now(),due=now()+15000,state="backfilling")
    if error:
        j["retry"]+=1
        j["due"]=now()+max(delay,30000*2**j["retry"])
        if j["retry"]<3 and error in ("offline","rate_limited"):
            return
        j["failed"].append(j["todo"].pop(0))
    else:
        j["todo"].pop(0)
        if not full:
            j["scanned"].append([lo,hi])
        elif lo==hi:
            j["truncated"].append([lo,hi])
        else:
            a,b=map(date.fromisoformat,(lo,hi))
            mid=a+timedelta(days=(b-a).days//2)
            j["todo"][:0]=[[str(mid+timedelta(days=1)),hi],[lo,str(mid)]]
    j["retry"]=0
    if not j["todo"]:
        j["state"]="potentially_truncated" if j["truncated"] else "failed" if j["failed"] else "verified_range"


def idle(service,r):
    db=r.db
    with db:
        db.execute("BEGIN IMMEDIATE")
        j=load(db,r.key)
        if j["state"] not in ("scanning","backfilling") or max(j["lease"],j.get("due",0))>now():
            return
        if j.get("continuous") and j["calls"]>=j["cap"]:
            if now()<j["renew_ms"]:
                return
            j.update(cap=j["calls"]+j["batch"],renew_ms=now()+86400000)
        if j.get("continuous") and service.spent(r)>=service.budget:
            return
        if j["calls"]>=j["cap"] or service.spent(r)>=service.budget:
            j["state"]="partial"
            save(db,r.key,j)
            return
        token=uuid4().hex
        j.update(lease=now()+180000,token=token,calls=j["calls"]+1)
        save(db,r.key,j)
    session=service.transport(service,r,token,2)
    session.window=tuple(map(date.fromisoformat,j["todo"][0]))
    with service.conn.lock:
        service.guard(r)
        try:
            session.run()
        except Exception:
            session.error="failed"
        service.guard(r)
        with db:
            db.execute("BEGIN IMMEDIATE")
            latest=load(db,r.key)
            if latest.get("token")!=token:
                return
            state=latest["state"]
            advance(latest,session.full,None if session.list_ok else session.error or "failed",session.delay)
            if session.list_ok:
                # Count observations per response. Only first revisions count as new.
                latest["last_progress"]=latest["checkpoint"]
                if hasattr(session,"history_unique"):
                    latest["observations"]=latest.get("observations",0)+session.history_unique
                    latest["new_records"]=latest.get("new_records",0)+session.history_new
                    if session.history_unique==0:
                        latest.setdefault("empty",[]).append(list(map(str,session.window)))
            if state in ("paused","cancelled"):
                latest["state"]=state
            if not latest.get("continuous") and latest["calls"]>=latest["cap"] and latest["state"]=="backfilling":
                latest["state"]="partial"
            if session.delay:
                db.execute("UPDATE sync_control SET blocked_ms=max(blocked_ms,?)"+WHERE,(now()+session.delay,*r.key))
            # Queue all remaining essential reads once, scoped to the current revision.
            if session.list_ok and state not in ("paused","cancelled"):
                for aid in getattr(session,"history_pending",()):
                    rev,summary,detail,laps=r.one("SELECT revision,summary_state,detail_state,lap_state FROM activities"+WHERE+" AND activity_id=?",aid)
                    if summary=='detected' or 'pending' in (detail,laps):
                        key=f"enrich/{aid}/{rev}"
                        if not r.one("SELECT 1 FROM sync_jobs"+WHERE+" AND job_key=?",key):
                            r.add("sync_jobs",job_id=uuid4().hex,job_key=key,priority=3,trigger_kind="history_enrich",status="queued")
            save(db,r.key,latest)


def install(app,service):
    @app.get("/api/v1/history")
    def status():
        with closing(service.store.connect()) as db:
            r=service.current(db)
            j=load(db,r.key if r else None)
            j.pop("token",None)
            return j

    @app.post("/api/v1/history/{action}")
    def command(action:str,first:date|None=None,last:date|None=None,cap:int=4,continuous:bool=False):
        with closing(service.store.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            r=service.current(db)
            if not r:
                raise HTTPException(409,"connection")
            j=load(db,r.key)
            if action=="start" and first and last:
                if j["state"] in ("scanning","backfilling","paused","partial") or j.get("lease",0)>now():
                    raise HTTPException(409,"active")
                old=j
                j=start(first,last,cap)
                if continuous:
                    j.update(continuous=True,batch=cap,renew_ms=now()+86400000)
                j["previous"] = old.get("previous",[])+([{k:old[k] for k in ("requested","state","calls","checkpoint") if k in old}] if "requested" in old else [])
                for k in ("scanned","truncated","failed"):
                    j[k]=old[k]
                j["todo"]=uncovered(j["todo"],j["scanned"])
                if not j["todo"]:
                    raise HTTPException(409,"already_scanned")
            elif action=="resume" and j["state"] in ("paused","partial") and j["todo"] and 1<=cap<=12:
                if j.get("continuous"):
                    j["state"]="scanning"
                else:
                    j.update(state="scanning",cap=max(j["cap"],j["calls"]+cap))
            elif action in ("pause","cancel") and j["state"] in ("scanning","backfilling","paused","partial"):
                j["state"]="paused" if action=="pause" else "cancelled"
            else:
                raise HTTPException(422,"transition")
            save(db,r.key,j)
        service.wake.set()
        return status()
