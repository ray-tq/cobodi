import json
import tempfile
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from backend.app import create_app
from backend.coros import Failure
from backend.ingest import LIST, SUMMARY, DETAIL, LAP, Ingest, WHERE
from backend.sync import HASHES, Session, Sync, MIN, retry_ms, now
from backend.detail import detail


class Memory:
    def __init__(self):
        self.data={}
    def read(self):
        return dict(self.data)
    def save(self,v):
        self.data=v


class SyncTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app=create_app(Path(tmp.name)/"test.db")
        self.s=self.app.state.sync
        self.conn=self.s.conn
        self.conn.vault=Memory()
        self.conn.http.close()
        self.conn.http=httpx.Client(transport=httpx.MockTransport(self.server))
        self.addCleanup(self.conn.http.close)
        self.calls=[]
        self.mode="normal"
        self.activate("a")
        self.db=self.s.store.connect()
        self.addCleanup(self.db.close)
        self.r=Ingest(self.db,"local","a")
        self.client=TestClient(self.app,base_url="http://127.0.0.1:8765")
        self.addCleanup(self.client.close)
        self.headers={"Origin":"http://127.0.0.1:8765","X-CoachBODI":"1"}
        schema=patch.object(Session,"_describe",lambda _,item:(item["name"],
            dict(read_only_hint=True,schema_sha256=HASHES[item["name"]])))
        schema.start()
        self.addCleanup(schema.stop)

    def activate(self,cid):
        self.conn.vault.save(dict(verified=1,connection_id=cid,expires=time.time()+3000,
                                  granted=["mcp.tools"],access="synthetic"))
        self.s.bind()

    def server(self,request):
        if request.url.path.endswith("revoke"):
            return httpx.Response(200)
        obj=json.loads(request.content)
        method=obj["method"]
        if self.mode=="offline":
            raise httpx.ConnectError("offline")
        if method=="initialize":
            result=dict(protocolVersion="2025-06-18",capabilities={"tools":{}})
        elif method=="notifications/initialized":
            return httpx.Response(202)
        elif method=="tools/list":
            result=dict(tools=[dict(name=k) for k in HASHES])
        else:
            name=obj["params"]["name"]
            self.calls.append(name)
            if self.mode=="limit":
                return httpx.Response(429,headers={"Retry-After":"120"})
            if self.mode=="auth":
                return httpx.Response(401)
            data={LIST:"1. Synthetic 2024-01-01\nDistance: 2 km | Duration: 0:20:00\nlabelId: 001 sportType: 100 startTimestamp: 1704067200 endTimestamp: 1704068400",
                  SUMMARY:"Average Heart Rate: 120 bpm",
                  DETAIL:"Seconds 0–3 (bpm): 140 0 130 125"} 
            if name==LAP:
                result=dict(structuredContent=dict(labelId="001",sportType=100,
                             lapGroups=[dict(laps=[dict(lapIndex=1,time=20)])]))
            elif self.mode=="bad" and name==DETAIL:
                result=dict(isError=True)
            else:
                result=dict(content=[dict(type="text",text=data[name])])
        return httpx.Response(200,json=dict(jsonrpc="2.0",id=obj["id"],result=result))

    def test_manual(self):
        url="/api/v1/sync/recent"
        self.assertEqual(self.client.post(url).status_code,403)
        ids=[self.client.post(url,headers=self.headers).json()["job_id"] for _ in range(3)]
        self.assertEqual(len(set(ids)),1)
        self.s.tick()
        self.assertEqual(self.s.status()["found"],1)
        self.assertEqual(self.calls,[LIST])
        self.s.tick()
        self.assertEqual(self.calls,[LIST,SUMMARY,DETAIL,LAP])
        self.assertEqual(self.db.execute("SELECT count(*),count(bpm) FROM recovery_samples").fetchone(),(4,3))
        self.assertEqual(self.s.status()["state"],"completed")
        self.s.cooldown=0
        self.s.trigger(True)
        self.s.tick()
        self.assertEqual(self.s.status()["state"],"no_new")
        self.assertEqual(self.db.execute("SELECT count(*) FROM activities").fetchone(),(1,))
        self.assertEqual(self.db.execute("SELECT count(*) FROM request_ledger").fetchone(),(14,))

    def test_switch_and_disconnect(self):
        self.s.tick()
        self.activate("b")
        with self.assertRaises(Failure):
            self.s.guard(self.r)
        self.s.tick()
        self.assertEqual(self.db.execute("SELECT count(distinct connection_id) FROM activities").fetchone(),(2,))
        self.assertEqual(self.db.execute("SELECT count(*) FROM sync_jobs WHERE connection_id='a' AND reason='disconnected'").fetchone(),(1,))
        self.client.post("/api/v1/coros/disconnect",headers=self.headers)
        self.s.tick()
        self.assertEqual(self.calls,[LIST,LIST])
        self.assertEqual(self.s.status()["state"],"disconnected")

    def test_limit(self):
        self.mode="limit"
        self.s.tick()
        self.assertEqual(self.s.status()["state"],"rate_limited")
        self.s.trigger(True)
        self.s.tick()
        self.assertEqual(self.calls,[LIST])
        self.assertEqual(retry_ms("120"),120000)
        self.assertIsNone(self.s.status()["last_success"])

    def test_budget(self):
        self.s.budget=0
        self.assertEqual(self.s.budget_status(self.r),(0,None))
        self.s.tick()
        self.assertEqual(self.calls,[])
        self.s.trigger(True)
        self.s.tick()
        self.s.tick()
        self.assertEqual(self.calls,[LIST])

    def test_offline(self):
        self.mode="offline"
        self.s.tick()
        self.assertEqual(self.s.status()["state"],"offline")
        self.mode="normal"
        self.s.trigger(online=True)
        self.s.tick()
        self.assertEqual(self.calls,[LIST])

    def test_unauthorized(self):
        self.mode="auth"
        self.s.tick()
        self.assertEqual(self.s.status()["state"],"auth")
        self.s.tick()
        self.assertEqual(len(self.calls),1)

    def test_restart(self):
        job=self.s.trigger(True)["job_id"]
        new=Sync(self.s.store,self.conn)
        new.bind()
        new.tick()
        self.assertEqual(new.status(job)["found"],1)
        self.assertEqual(self.calls,[LIST])

    def test_partial(self):
        self.mode="bad"
        self.s.tick()
        self.s.tick()
        self.assertEqual(self.s.status()["state"],"partial")
        self.assertEqual(self.db.execute("SELECT detail_state,summary_state FROM activities").fetchone(),("failed","persisted"))

    def test_slots(self):
        _,samples,missing=detail({"data":[{"detail":{"recovery":[{"offsetSeconds":0,"bpm":None}],"unmapped":42}}]})
        self.assertEqual(samples,{0:None})
        self.assertEqual(missing,1)
        for invalid in ["Seconds 1-3 (bpm): 140 130","Seconds 0-0 (bpm): 400"]:
            with self.assertRaises(Failure):
                detail(invalid)

    def test_expected_wrong_sport(self):
        self.s.set_expected(self.r,1704068400000,300)
        self.s.tick()
        self.assertEqual(self.s.control(self.r)["expected_sport"],300)
        self.assertIsNotNone(self.s.control(self.r)["expected_ms"])

    def test_refresh(self):
        self.conn.vault.data["expires"]=0
        def refresh():
            self.conn.vault.data["expires"]=time.time()+3000
            self.conn.vault.data["connection_id"]="b"
        with patch.object(self.conn,"refresh_only",side_effect=refresh):
            with self.assertRaises(Failure):
                self.s.tick()
        self.assertFalse(self.calls)

    def test_idempotency_and_priority(self):
        self.s.cooldown=0
        self.r.enqueue("recent",1,"adaptive")
        job=self.s.manual("first")["job_id"]
        self.assertEqual(self.db.execute("SELECT priority FROM sync_jobs").fetchone(),(0,))
        self.s.tick()
        self.assertEqual(self.s.manual("first")["job_id"],job)
        self.assertEqual(self.calls,[LIST])

    def test_background_reclaim_and_trigger(self):
        self.s.tick()
        self.s.tick()
        self.s.set_expected(self.r,now()-3*MIN,100)
        self.s.tick()
        self.assertEqual(self.s.control(self.r)["fast_index"],1)
        self.assertEqual(self.calls.count(LIST),2)

    def test_disconnect_queued(self):
        key=self.s.manual()["job_id"]
        self.conn.vault.save({})
        self.s.bind()
        self.s.tick()
        self.assertEqual(self.db.execute("SELECT reason FROM sync_jobs WHERE job_id=?",(key,)).fetchone(),("disconnected",))
        self.assertFalse(self.calls)

    def test_worker_lifespan(self):
        with TestClient(self.app,base_url="http://127.0.0.1:8765") as web:
            for _ in range(100):
                state=web.get("/api/v1/sync/status").json()
                if state["state"]=="completed":
                    break
                time.sleep(.04)
            self.assertEqual(state["state"],"completed")
            self.assertEqual(self.calls,[LIST,SUMMARY,DETAIL,LAP])
        self.assertTrue(self.s.stop.is_set())

    def test_parallel_manual(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs=list(pool.map(self.s.manual,["same"]*4))
        self.assertEqual(len({j["job_id"] for j in jobs}),1)
        self.s.tick()
        self.assertEqual(self.calls,[LIST])

    def test_replay_missing_outbox(self):
        self.r.fetch(lambda *args:{"content":[{"type":"text","text":"1. Test 2024-01-01\nlabelId: 001 sportType: 100 startTimestamp: 1704067200 endTimestamp: 1704068400"}]},LIST,"sync")
        self.r.enqueue("recent",0,"manual")
        with self.db:
            self.db.execute("UPDATE outbox SET created_ms=?", (now()+1,))
        self.s.tick()
        self.assertFalse(self.db.execute("SELECT 1 FROM outbox WHERE delivered_ms IS NULL").fetchone())
