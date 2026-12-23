"""004A one-shot persistence check. Output is limited to aggregate technical facts."""
from contextlib import closing
from pathlib import Path
import os
from backend.platform_store import profile, vault_name
import sqlite3
import sys
import time
from uuid import uuid4

from backend.app import Store, OWNER
from backend.coros import ActivityReader, Connection, AUTH_SCOPE, existing_client, Failure
from backend.ingest import Ingest, LIST, SUMMARY, DETAIL, LAP, WHERE, require, records, decode
from foundation.typed import check


def migrate_local(folder):
    path = folder/"coach.sqlite3"
    require(path.is_file())
    client = existing_client(folder/"coros-client.txt")
    vault = (folder/vault_name()).read_bytes()
    with closing(sqlite3.connect(path)) as db:
        check(db)
        previous = db.execute("PRAGMA user_version").fetchone()[0]
        require(previous in (2,3))
        def snapshot(db):
            return [db.execute("SELECT * FROM "+t+" ORDER BY rowid").fetchall()
                    for t in ("subjects","preferences","usage_ledger","sessions","imports")]
        before = snapshot(db)
    store = Store(path)
    with closing(store.connect()) as db:
        check(db)
        require(snapshot(db)==before and db.execute("PRAGMA user_version").fetchone()==(3,))
    require(client==existing_client(folder/"coros-client.txt") and vault==(folder/vault_name()).read_bytes())
    print("schema",previous,"to 3, original rows and client/vault unchanged")
    return store


class Verification(ActivityReader):
    def __init__(self,conn,folder,repo):
        super().__init__(conn.http,folder)
        self.repo = repo
        self.sent = set()
        self.expected = None
        self.results = {}
        self.events = []
        self.client.event_hooks = {"request":[self.before],"response":[self.after]}

    def before(self,request):
        import json
        from backend.coros import RESOURCE
        if self.events:
            self.account()
        body = json.loads(request.content)
        require(str(request.url)==RESOURCE and request.method=="POST")
        name = body["method"]
        if name=="tools/call":
            require(body["params"]==self.expected)
            name = self.expected["name"]
            require(name in (LIST,SUMMARY,DETAIL,LAP))
        else:
            require(name in ("initialize","notifications/initialized","tools/list"))
        require(name not in self.sent)
        self.sent.add(name)
        self.events.append([name,time.monotonic(),None])

    def after(self,response):
        self.events[-1][2]=response

    def account(self):
        if not self.events:
            return
        method,started,response = self.events.pop()
        byte_count = response.num_bytes_downloaded if response is not None else None
        status = response.status_code if response is not None else None
        ms = round((time.monotonic()-started)*1000)
        self.results[method]=(status,byte_count,ms)
        with self.repo.db:
            if method in (LIST,SUMMARY,DETAIL,LAP):
                self.repo.db.execute("""UPDATE request_ledger SET http=?,bytes=?,latency_ms=? WHERE rowid=(
                    SELECT max(rowid) FROM request_ledger WHERE owner=? AND connection_id=? AND method=?)""",
                    (status,byte_count,ms,*self.repo.key,method))
            else:
                self.repo.add("request_ledger",request_id=uuid4().hex,method=method,
                              http=status,bytes=byte_count,latency_ms=ms,status="received" if status in (200,202) else "failed")

    def _invoke(self,send,name,arguments):
        while self.events:
            self.account()
        require(self.discovery["complete"])
        hashes = {LIST:"2b53706a4ca0",SUMMARY:"54dc05d1e239",DETAIL:"269fc7d5a3f1",LAP:"1da1d7592ef8"}
        for tool,digest in hashes.items():
            item=self.discovery["tools"][tool]
            require(item["read_only_hint"] and item["schema_sha256"].startswith(digest))
        first = None
        def rpc(tool,args):
            nonlocal first
            self.expected = dict(name=tool,arguments=args)
            result = send("tools/call",self.expected,20+len(self.sent))
            if tool==LIST:
                first=result
            return result
        try:
            ids=self.repo.fetch(rpc,LIST,"sync")
        finally:
            self.account()
        require(0<len(ids)<=5)
        rows=records(decode(first))
        with self.repo.db:
            for row in rows:
                rid=self.repo.one("SELECT request_id FROM request_ledger"+WHERE+" AND method=?",LIST)[0]
                require(self.repo.upsert(row,rid) in ids)
        validate(self.repo,len(ids))
        target=next((a for a in ids if self.repo.activity(a)[1]==100),ids[0])
        for tool,intent in ((SUMMARY,"sync"),(DETAIL,"enrich"),(LAP,"enrich")):
            try:
                self.repo.fetch(rpc,tool,intent,target)
            except Failure:
                print(tool,"not persisted")
                if not self.events or self.events[-1][2] is None or self.events[-1][2].status_code!=200:
                    raise
            finally:
                self.account()
        return first


def validate(repo,expected=None):
    check(repo.db)
    count=repo.one("SELECT count(*) FROM activities"+WHERE)[0]
    require(0<count<=5 and (expected is None or count==expected))
    require(repo.one("SELECT count(*) FROM activity_revisions"+WHERE)[0]==count)
    require(repo.one("SELECT count(*) FROM activity_revisions"+WHERE+
                     " AND distance_m IS NOT NULL AND json_extract(units,'$.distance_m') IN ('km','m')")[0]>0)
    require(repo.one("SELECT count(*) FROM activity_revisions"+WHERE+" AND elapsed_s=end_s-start_s")[0]==count)
    print("ownership, revisions, distance units, elapsed and integrity PASS",count)


def run(folder,mode):
    if mode=="--migrate":
        migrate_local(folder)
        return
    path=folder/"coach.sqlite3"
    require(path.is_file())
    with closing(sqlite3.connect(path)) as db:
        require(db.execute("PRAGMA user_version").fetchone()==(3,))
        db.execute("PRAGMA foreign_keys=ON")
        if mode=="--restart-check":
            key=db.execute("SELECT connection_id FROM provider_connections WHERE owner=?",(OWNER,)).fetchall()
            require(len(key)==1)
            repo=Ingest(db,OWNER,key[0][0])
            validate(repo)
            print(db.execute("SELECT method,status,http,bytes,latency_ms FROM request_ledger WHERE owner=? AND connection_id=?",repo.key).fetchall())
            for table in ("activity_summaries","activity_details","activity_laps"):
                print(table,repo.one("SELECT count(*) FROM "+table+WHERE)[0]>0)
            return
        require(mode=="--bounded-004A")
        conn=Connection(folder)
        existing_client(conn.client_id)
        status=conn.status()
        require(status["state"]=="connected" and set(status["granted"])==set(AUTH_SCOPE.split()))
        require(not db.execute("SELECT 1 FROM provider_connections WHERE owner=?",(OWNER,)).fetchone())
        (folder/"typed-004A.attempt").touch(exist_ok=False)
        probe=Verification(conn,folder,Ingest.create(db,OWNER))
        try:
            probe.read_one(conn.vault.read()["access"])
        finally:
            while probe.events:
                probe.account()
            print(probe.results)


if __name__=="__main__":
    try:
        run(profile(),sys.argv[1])
    except Exception as exc:
        print("Stopped",type(exc).__name__)
        sys.exit(1)
