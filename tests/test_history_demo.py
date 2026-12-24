"""R03 acceptance scenario. Only temporary SQLite files and MockTransport."""
import json
import unittest
from contextlib import closing
from datetime import datetime, timezone
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
import test_sync as base
from backend.app import create_app
from backend.ingest import LIST, SUMMARY, DETAIL, LAP, Ingest
from backend.sync import DAY


def entry(day):
    stamp=int(datetime(2024,1,day,7,tzinfo=timezone.utc).timestamp())
    return (f"Synthetic 2024-01-{day:02d}\nDistance: 2 km | Duration: 0:20:00\n"
            f"Average Pace: 10:00 /km\nlabelId: {day} sportType: 100 "
            f"startTimestamp: {stamp} endTimestamp: {stamp+1200}")


class HistoryDemo(unittest.TestCase):
    setUp=base.SyncTests.setUp
    activate=base.SyncTests.activate

    def server(self,request):
        obj=json.loads(request.content)
        if obj["method"]!="tools/call":
            return base.SyncTests.server(self,request)
        args=obj["params"]["arguments"]
        method=obj["params"]["name"]
        self.calls.append(method)
        if method==LIST:
            day=args["startDate"]
            if day=="20240101" and not self.retry:
                self.retry=True
                return httpx.Response(429,headers={"Retry-After":"120"})
            days={"20240115":[21,20],"20240108":[],"20240101":[2]}[day]
            text="\n".join(f"{i}. {entry(n)}" for i,n in enumerate(days,1)) or "0 records"
        elif method==SUMMARY:
            text="Average Heart Rate: 120 bpm | Distance: 2 km | Average Pace: 10:00 /km"
        elif method==DETAIL:
            text="Seconds 0–2 (bpm): 130 128 127"
        elif method==LAP:
            text=json.dumps(dict(labelId=args["labelId"],sportType=100,lapGroups=[
                dict(laps=[dict(lapIndex="1",distance=2,distanceUnit="km",time=1200000,timeUnit="ms")])]))
        else:
            raise AssertionError(method)
        return httpx.Response(200,json=dict(jsonrpc="2.0",id=obj["id"],result=dict(
            content=[dict(type="text",text=text)])))

    def observe(self,stage):
        cv=self.client.get('/api/v1/activity/coverage').json()
        state=self.client.get('/api/v1/sync/center').json()
        return cv,state

    def test_end_to_end(self):
        self.retry=False
        calendar=self.client.get("/api/v1/activity/calendar?demo=A")
        calendar.raise_for_status()
        self.assertNotIn("demoProfiles",calendar.json())
        self.clock=1735689600000
        for module in ('backend.sync','backend.history','backend.ingest','foundation.typed'):
            timer=patch(module+'.now',lambda:self.clock)
            timer.start()
            self.addCleanup(timer.stop)
        self.s.budget=4
        # A previously discovered activity overlaps the last historical response.
        self.r.fetch(lambda *_:dict(content=[dict(type="text",text="1. "+entry(2))]),LIST,"sync")
        self.client.post('/api/v1/sync/options?auto=false',headers=self.headers).raise_for_status()

        def command(action):
            resp=self.client.post('/api/v1/history/'+action,headers=self.headers)
            resp.raise_for_status()
            return resp.json()
        job=command('start?first=2024-01-01&last=2024-01-21&cap=2&continuous=true')
        self.assertEqual(len(job['todo']),3)
        command("pause")
        self.s.tick()
        self.assertEqual(self.calls,[])
        command("resume")
        self.s.tick()
        cv,state=self.observe('waiting')
        self.assertEqual((state['spent'],state['pending'],len(cv['history']['todo'])),(4,1,2))
        self.assertEqual(state['budget_release'],self.clock+DAY+1)
        self.assertEqual(self.calls,[LIST,SUMMARY,DETAIL,LAP])
        path=self.s.store.path
        self.client.close()
        self.db.close()
        self.conn.http.close()
        self.app=create_app(path)
        self.s=self.app.state.sync
        self.s.budget=4
        self.conn=self.s.conn
        self.conn.vault=base.Memory()
        self.conn.http.close()
        self.conn.http=httpx.Client(transport=httpx.MockTransport(self.server))
        self.addCleanup(self.conn.http.close)
        self.activate("a")
        self.client=TestClient(self.app,base_url="http://127.0.0.1:8765")
        self.addCleanup(self.client.close)
        self.assertEqual(self.observe('restart')[0]['history'],cv['history'])
        self.clock+=DAY
        self.assertEqual(self.observe("boundary")[1]["spent"],4)
        self.assertEqual(len(self.calls),4)
        self.clock+=1
        for _ in range(3):
            self.s.tick()
            self.clock+=16000
        cv,state=self.observe('empty')
        self.assertEqual(cv['history']['empty'],[['2024-01-08','2024-01-14']])
        self.assertEqual(state['pending'],0,(self.calls,state['spent'],cv['essential_jobs']))
        self.clock+=DAY
        self.s.tick()
        self.assertTrue(self.retry)
        n=len(self.calls)
        self.clock+=119999
        self.s.tick()
        self.assertEqual(len(self.calls),n)
        self.clock+=1
        self.s.tick()
        cv,state=self.observe('complete')
        j=cv['history']
        self.assertEqual((j['state'],j['observations'],j['new_records']),('verified_range',3,2))
        self.assertEqual((len(j['scanned']),j['todo'],j['failed']),(3,[],[]))
        self.assertEqual(cv['count'],3)
        self.assertEqual(cv['candidates'],0)
        self.assertEqual(cv['enrichment']['summary']['persisted'],3)
        self.assertEqual(state["pending"],1)
        self.clock+=DAY+1
        self.s.tick()
        self.assertEqual(self.observe("enriched")[1]["pending"],0)
        with closing(self.s.store.connect()) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM activity_revisions').fetchone()[0],3)
            self.assertEqual(db.execute("SELECT count(*) FROM activities WHERE detail_state='partial' AND lap_state='partial'").fetchone()[0],3)
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
        feed=self.client.get('/api/v1/activity/list').json()
        self.assertEqual(len(feed['items']),3)
        for item in feed['items']:
            self.assertEqual((item['meters'],item['seconds']),(2000,1200))
            lap=self.client.get('/api/v1/activity/item/'+item['id']).json()['laps'][0]
            self.assertEqual((lap['meters'],lap['seconds']),(2000,1200))
