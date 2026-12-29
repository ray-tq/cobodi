"""Read-only, no app startup, network or personal values in output."""
from contextlib import closing
from datetime import datetime, timedelta
from decimal import Decimal
import sqlite3
from zoneinfo import ZoneInfo
from backend.platform_store import profile
from backend.registry import ZONE
from backend.intelligence import LocalAnalytics
from foundation.analytics import Analysis
from foundation.skills import Engine
from foundation.typed import Scope, now


def compare(db, first, last, zone):
    keys=db.execute("SELECT owner,connection_id FROM provider_connections WHERE active=1 AND owner='local'").fetchall()
    if len(keys)!=1 or db.execute("PRAGMA user_version").fetchone()[0]!=7:
        raise ValueError("require one active local v7 connection")
    scope=Scope(db,*keys[0])
    stamp=now()
    engine=Engine(None,None,lambda:stamp)
    query=Analysis("road",first,last)
    rows=db.execute("""
        SELECT v.start_s,v.end_s,v.distance_m,json_extract(v.units,'$.distance_m'),v.elapsed_s
        FROM activity_revisions v JOIN activities a USING(owner,connection_id,activity_id,revision)
        JOIN request_ledger l ON l.owner=v.owner AND l.connection_id=v.connection_id AND l.request_id=v.request_id
        WHERE v.owner=? AND v.connection_id=? AND a.sport=100 AND v.parser=1 AND v.schema_version=3
        AND l.method='querySportRecords' AND l.status='stored' AND a.persisted_ms BETWEEN 1 AND ?
        AND v.start_s<=v.end_s AND v.end_s<=?
    """,(*keys[0],stamp,stamp//1000))
    data=[(b-a,Decimal(str(m)) if u in ("km","m") and m is not None and 0<=m<1e12 else None,e==b-a)
          for a,b,m,u,e in rows if first<=datetime.fromtimestamp(a,zone).date()<=last]
    pairs=[(s,m) for s,m,ok in data if ok and s and m]
    expected=[len(data),sum(m for _,m,_ in data if m is not None),sum(s for s,_,ok in data if ok),
              1000*sum(s for s,_ in pairs)/sum(m for _,m in pairs)] if pairs else []
    if not expected:
        return "INSUFFICIENT"
    for k,target,tol in zip(("count","meters","elapsed","elapsed_pace"),expected,("0",".01","0",".1")):
        got=engine.analyze("activity."+k,query,LocalAnalytics(scope))
        if got.value is None or abs(Decimal(str(got.value))-target)>Decimal(tol):
            return "FAIL"
    return "PASS"


if __name__=="__main__":
    with closing(sqlite3.connect((profile()/"coach.sqlite3").as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        setting=db.execute("SELECT zone FROM display_settings WHERE owner='local'").fetchone()
        zone=ZoneInfo(setting[0]) if setting else ZONE
        day=datetime.now(zone).date()
        for label,first in [("day",day),("week",day-timedelta(days=day.weekday())),
                            ("month",day.replace(day=1)),("rolling",day-timedelta(days=365))]:
            print(label,compare(db,first,day,zone))
