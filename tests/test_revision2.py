import sqlite3
from pathlib import Path
import unittest
from unittest.mock import patch
from datetime import date
import test_sync as base
from backend.quality import state,report
from backend.ingest import LIST,SUMMARY,DETAIL,LAP,Failure
from backend.history import idle
from foundation.typed import restore_copy,check
from scripts.activity_fixture import reply


class Revision(unittest.TestCase):
    setUp=base.SyncTests.setUp
    activate=base.SyncTests.activate
    server=base.SyncTests.server

    def post(self,path):
        return self.client.post('/api/v1/'+path,headers=self.headers)

    def test_session_batch(self):
        self.post('history/start?first=2024-01-01&last=2024-01-07&cap=1')
        idle(self.s,self.r)
        self.assertEqual(self.calls,[LIST,SUMMARY,DETAIL,LAP])
        self.assertEqual(self.db.execute('SELECT count(*) FROM request_ledger WHERE priority=2').fetchone()[0],7)
        self.assertEqual(self.client.get('/api/v1/history').json()['state'],'verified_range')
        self.assertEqual(self.client.get('/api/v1/activity/coverage').json()['metrics']['road']['hr']['verified'],1)

    def test_zone_and_pause(self):
        self.assertEqual(self.post('sync/options?zone=Bad/Name').status_code,422)
        self.assertFalse(self.post('sync/options?auto=false').json()['enabled'])
        self.s.tick()
        self.assertEqual(self.calls,[])
        self.post('sync/recent')
        self.s.tick()
        self.assertEqual(self.calls,[LIST])
        url='/api/v1/activity/list'
        original=self.client.get(url).json()['items'][0]
        self.post('sync/options?zone=America/New_York')
        item=self.client.get(url).json()['items'][0]
        self.assertEqual(item['day'],'2023-12-31')
        self.assertEqual(item['start'],original['start'])
        self.assertEqual(item['source_day'],original['source_day'])
        self.assertEqual(item['id'],original['id'])
        self.assertTrue(self.post('sync/options?auto=true').json()['enabled'])

    def test_applicability(self):
        a=dict(sport='strength',source='COROS',summary='detected',detail='pending',laps='pending',candidate=False)
        self.assertEqual(state(a,'meters'),'not_applicable')
        self.assertEqual(state(dict(a,sport='swim'),'power'),'not_applicable')
        self.assertEqual(state(dict(a,sport='other'),'pace'),'unknown_applicability')
        self.assertEqual(state(a,'hr'),'not_enriched')
        self.assertEqual(state(dict(a,laps='failed'),'sets'),'parser_rejected')
        self.assertEqual(state(dict(a,source='CSV'),'hr'),'provider_unsupported')
        self.assertEqual(state(dict(a,detail='partial',summary='persisted'),'hr'),'missing')
        self.assertEqual(report([a])['strength']['meters']['applicable'],0)

    def test_lap_envelopes(self):
        self.s.tick()
        aid=self.db.execute('SELECT activity_id FROM activities').fetchone()[0]
        lap=dict(lapIndex="1",time=30000,timeUnit='ms',distance=.1,distanceUnit='km',avgHr=None,unexpected=True)
        sample=dict(data=dict(labelId="001",sportType=100,lapGroups=[dict(laps=[[lap,lap],{'lapIndex':None},{'isTotal':True}])]))
        self.r.fetch(reply(sample),LAP,'enrich',aid)
        self.assertEqual(self.db.execute("SELECT count(*),json_extract(extension,'$.meters'),json_extract(extension,'$.seconds') FROM activity_laps").fetchone(),(1,100,30))
        with self.assertRaises(Failure):
            self.r.fetch(reply(dict(data=dict(labelId="different",sportType=100))),LAP,'enrich',aid)
        self.assertEqual(self.db.execute("SELECT count(*) FROM activity_laps").fetchone()[0],1)
        self.assertEqual(self.db.execute("SELECT reason FROM field_diagnostics WHERE field='lap'").fetchone()[0],'envelope')

    def test_restore_v6(self):
        dbpath=Path(self.db.execute("PRAGMA database_list").fetchone()[2])
        backup,=dbpath.parent.glob('*.pre007-*.bak')
        target=dbpath.with_suffix('.prev')
        restore_copy(backup,target)
        old=sqlite3.connect(target)
        self.addCleanup(old.close)
        check(old)
        self.assertEqual(old.execute('PRAGMA user_version').fetchone(),(6,))
