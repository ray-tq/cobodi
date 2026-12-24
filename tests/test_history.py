from contextlib import closing
import sqlite3
import unittest
from datetime import date,datetime,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from unittest.mock import patch
import test_sync as base
from backend import history,readmodel
from backend.registry import registry
from foundation.typed import restore_copy,check,now
from foundation.imports import FileAdapter


class History(unittest.TestCase):
    setUp=base.SyncTests.setUp
    activate=base.SyncTests.activate
    server=base.SyncTests.server

    def command(self,action):
        return self.client.post('/api/v1/history/'+action,headers=self.headers)

    def test_steps(self):
        self.s.tick()
        self.s.tick()
        self.assertEqual(self.command('start?first=2024-01-01&last=2024-01-07').status_code,200)
        self.assertEqual(self.command('pause').json()['state'],'paused')
        self.s.tick()
        self.assertEqual(history.load(self.db,self.r.key)['calls'],0)
        self.command('resume')
        self.s.tick()
        j=history.load(self.db,self.r.key)
        self.assertEqual(j['state'],'verified_range',j)
        self.assertEqual(j['calls'],1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM request_ledger WHERE priority=2").fetchone()[0],4)
        self.activate('b')
        self.assertEqual(self.client.get('/api/v1/history').json()['state'],'not_started')

    def test_budget_and_cancel(self):
        self.command('start?first=2024-01-01&last=2024-01-15')
        self.s.budget=1
        self.s.tick()
        history.idle(self.s,self.r)
        self.assertEqual(history.load(self.db,self.r.key)['state'],'partial')
        self.assertEqual(self.command('cancel').json()['state'],'cancelled')
        self.assertEqual(self.command('resume').status_code,422)

    def test_split_and_retry(self):
        j=history.start(date(2024,1,1),date(2024,1,2),4)
        history.advance(j,True,None,0)
        self.assertEqual(len(j['todo']),2)
        history.advance(j,True,None,0)
        self.assertEqual(len(j['truncated']),1)
        history.advance(j,False,'rate_limited',120000)
        self.assertGreater(j['due'],now()+110000)
        history.advance(j,False,None,0)
        self.assertEqual(j['state'],'potentially_truncated')

    def test_calendar(self):
        adapter=FileAdapter(self.db,'local')
        data='external_id,sport,start_utc,duration_s,distance_m\n'
        for i,k in enumerate(['ride','bike','cycling','unknown','core','strength']):
            data+=f'{i},{k},2024-02-29T16:59:0{i}Z,{600 if i<2 else 1200},1000\n'
        adapter.ingest(data.encode(),'csv',1)
        url='/api/v1/activity/calendar?mode=month&anchor=2024-02-29'
        c=self.client.get(url).json()
        self.assertEqual(len(c['days']),29)
        self.assertEqual(c['days'][-1]['state'],'unresolved')
        self.assertEqual(c['totals']['ambiguous'],2)
        self.assertEqual(c['totals']['sports']['cycling']['meters'],1000)
        self.assertEqual(c['coverage']['coros']['count'],0)
        self.assertEqual(self.client.get(url.replace('calendar','recap')).json(),c)
        self.assertEqual(registry()['core']['icon'],registry()['strength']['icon'])
        with patch.object(readmodel,'ZONE',ZoneInfo('Asia/Tokyo')):
            self.assertEqual(self.client.get(url).json()['totals']['count'],0)
        with patch.object(readmodel,'ZONE',ZoneInfo('America/New_York')):
            adapter.ingest((data.splitlines()[0]+'\ndst,run,2024-07-01T04:15:00Z,3600,5000\n').encode(),'csv',2)
            self.assertEqual(self.client.get('/api/v1/activity/list?sport=road').json()['items'][0]['day'],'2024-07-01')
        self.assertEqual(self.client.get('/api/v1/activity/calendar?anchor=2025-01-01').json()['first'],'2024-12-30')

    def test_restore(self):
        path=Path(self.db.execute('PRAGMA database_list').fetchone()[2])
        backup,=path.parent.glob('*.pre006-*.bak')
        dest=path.with_suffix('.restore')
        restore_copy(backup,dest)
        old=sqlite3.connect(dest)
        self.addCleanup(old.close)
        self.assertEqual(old.execute('PRAGMA user_version').fetchone(),(5,))
        check(old)
        check(self.db)

    def test_push_fixture_only(self):
        from hmac import compare_digest
        seen=set()
        def receive(secret,event,stamp):
            if not compare_digest(secret,'fixture') or abs(stamp-now())>60000 or event in seen:
                return False
            seen.add(event)
            self.r.enqueue('recent',1,'adaptive')
            return True
        self.assertFalse(receive('invalid','x',now()))
        self.assertFalse(receive('fixture','x',0))
        self.assertTrue(receive('fixture','x',now()))
        self.assertFalse(receive('fixture','x',now()))
        self.s.tick()
        self.assertEqual(self.calls,[base.LIST])

    def test_registry_parity(self):
        import json
        from backend.registry import IMPORTS
        ts=Path("web/app/sports.ts").read_text(encoding="utf8").splitlines()[0]
        self.assertEqual(json.loads(ts.split(">=")[1]),registry())
        self.assertEqual({registry()[IMPORTS[k]]['icon'] for k in ['walking','hiking','trekking']},{'walking','hiking','trekking'})
        self.assertEqual(len({IMPORTS[k] for k in ['walking','hiking','trekking']}),3)
        self.assertEqual(registry()['road']['title'],'Chạy')

    def test_measured_duration(self):
        from backend.ingest import SUMMARY
        from scripts.activity_fixture import reply
        self.s.tick()
        ident=self.db.execute('SELECT activity_id FROM activities').fetchone()[0]
        self.r.fetch(reply('Duration: 0:18:30'),SUMMARY,'sync',ident)
        self.assertEqual(self.db.execute('SELECT workout_s FROM activity_summaries').fetchone()[0],1110)

    def test_checkpoint_resume(self):
        self.command('start?first=2024-01-01&last=2024-01-07')
        self.s.tick()
        self.s.tick()
        self.s.tick()
        j=self.command('start?first=2023-12-25&last=2023-12-31').json()
        self.assertEqual(j['scanned'],[['2024-01-01','2024-01-07']])
        self.assertEqual(j['previous'][0]['state'],'verified_range')

    def test_subtract_verified_days(self):
        self.assertEqual(history.uncovered([["2024-01-01","2024-01-07"]],
            [["2024-01-03","2024-01-05"]]),[["2024-01-06","2024-01-07"],["2024-01-01","2024-01-02"]])

    def test_bounded_continuation(self):
        self.s.tick()
        self.s.tick()
        self.command("start?first=2024-01-01&last=2024-01-15&cap=1&continuous=true")
        self.s.budget=1
        history.idle(self.s,self.r)
        self.assertEqual(history.load(self.db,self.r.key)["calls"],0)
        self.s.budget=48
        history.idle(self.s,self.r)
        self.command("pause")
        self.command("resume")
        j=history.load(self.db,self.r.key)
        self.assertEqual((j["calls"],j["cap"]),(1,1))
        with self.db:
            j.update(due=0,renew_ms=0)
            history.save(self.db,self.r.key,j)
        history.idle(self.s,self.r)
        self.assertEqual(history.load(self.db,self.r.key)["calls"],2)

    def test_rolling_budget_release_and_reopen(self):
        ts=now()
        self.s.budget=2
        from backend.sync import DAY
        with self.db:
            for i,(name,priority,status) in enumerate([
                ('initialize',1,'received'),('querySportRecords',0,'stored'),
                ('querySportRecords',1,'failed'),('queryActivitySummary',3,'stored'),
                ('queryActivityLapData',2,'stored')]):
                self.r.add("request_ledger",request_id="release"+str(i),method=name,
                    priority=priority,status=status,created_ms=ts-DAY+i)
        with patch("backend.sync.now",return_value=ts+3):
            with closing(self.s.store.connect()) as fresh:
                self.assertEqual(self.s.budget_status(self.s.current(fresh)),(2,ts+4))
        with patch("backend.sync.now",return_value=ts+4):
            self.assertEqual(self.s.budget_status(self.r),(1,None))

    def test_history_overlap_counts(self):
        self.s.tick()
        self.s.tick()
        self.command("start?first=2024-01-01&last=2024-01-07")
        self.s.tick()
        j=history.load(self.db,self.r.key)
        self.assertEqual((j['observations'],j['new_records']),(1,0))
        self.assertGreater(j['last_progress'],0)
        self.assertEqual(self.db.execute('SELECT count(*) FROM activities').fetchone()[0],1)
        report=self.client.get('/api/v1/activity/coverage').json()['endpoints']
        self.assertEqual(report['detail']['retrieval']['stored'],1)
        self.assertEqual(report['detail']['contract']['partial'],1)
        self.assertEqual(report['laps']['contract']['partial'],1)

    def test_empty_history_window(self):
        self.s.tick()
        self.s.tick()
        self.command("start?first=2023-12-10&last=2023-12-16")
        with patch('backend.ingest.records',return_value=[]):
            self.s.tick()
        j=history.load(self.db,self.r.key)
        self.assertEqual(j['empty'],j['scanned'])
        self.assertEqual((j['observations'],j['new_records']),(0,0))
        self.assertEqual(self.db.execute('SELECT count(*) FROM activities').fetchone()[0],1)

    def test_first_history_page_is_new_once(self):
        self.command("start?first=2024-01-01&last=2024-01-07")
        history.idle(self.s,self.r)
        j=history.load(self.db,self.r.key)
        self.assertEqual((j['observations'],j['new_records']),(1,1))
        self.assertEqual(j['scanned'],[['2024-01-01','2024-01-07']])
        self.assertEqual(self.db.execute("SELECT count(*) FROM activities").fetchone()[0],1)
