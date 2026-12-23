import unittest
from datetime import date
import test_sync as base
from backend.readmodel import aggregate,analytics
from backend.ingest import HR,LOAD,PR,LIST
from backend.sync import LIFECYCLE
from foundation.imports import FileAdapter
from scripts.activity_fixture import reply


class Reads(unittest.TestCase):
    setUp=base.SyncTests.setUp
    activate=base.SyncTests.activate
    server=base.SyncTests.server

    def get(self,route):
        r=self.client.get('/api/v1/activity/'+route)
        self.assertEqual(r.status_code,200,r.text[:80])
        return r.json()

    def csv(self,external,owner='local',sport='run'):
        data=f'external_id,sport,start_utc,duration_s,distance_m\n{external},{sport},2024-01-01T00:00:00Z,1200,2000\n'
        FileAdapter(self.db,owner).ingest(data.encode(),'csv',1704069000)

    def test_scope_and_candidates(self):
        self.s.tick()
        self.csv('coros:a:001')
        self.db.execute("INSERT INTO subjects VALUES('other')")
        self.csv('hidden','other')
        self.assertEqual(self.get('list')['items'][0]['provenance'],['COROS','CSV'])
        self.assertEqual(self.get('coverage')['count'],1)
        self.csv('ambiguous')
        self.csv('core','local','core')
        self.assertEqual(self.get('coverage')['candidates'],2)
        self.assertEqual(self.get('list?sport=core')['total'],1)
        self.assertEqual(self.get('list?start=2024-01-02')['total'],0)
        uid=self.get('list?q=COROS')['items'][0]['id']
        self.activate('b')
        self.assertEqual(self.get('list?q=COROS')['total'],0)
        self.assertEqual(self.client.get('/api/v1/activity/item/'+uid).status_code,404)
        self.assertEqual(self.db.execute("SELECT count(*) FROM activities").fetchone()[0],1)

    def test_manual_and_recovery(self):
        before=self.get('version')
        self.client.post('/api/v1/sync/recent',headers=self.headers)
        self.s.tick()
        self.assertNotEqual(before,self.get('version'))
        a=self.get('overview')['recent'][0]
        self.assertIsNone(a['hr'])
        self.s.tick()
        n=len(self.calls)
        path='item/'+a['id']
        self.assertEqual(self.get(path)['activity']['hr'],120)
        self.assertEqual(len(self.get(path+'/laps')),1)
        self.assertEqual([v['bpm'] for v in self.get(path+'/recovery')],[140,None,130,125])
        self.assertEqual(len(self.calls),n)

    def test_failed_enrichment(self):
        self.mode='bad'
        self.s.tick()
        self.s.tick()
        self.assertEqual(self.get('list')['items'][0]['detail'],'failed')

    def test_cap(self):
        self.s.limit=1
        self.s.tick()
        self.assertEqual(self.calls,[LIST]*3)
        self.assertEqual(self.get('coverage')['count'],1)
        self.assertEqual(len(self.get('coverage')['gaps']),3)

    def test_weights(self):
        a=dict(day='2024-01-01',sport='road',pace=300,meters=1000,seconds=300,hr=120,gain=5,candidate=False)
        b=dict(a,pace=400,meters=3000,seconds=1200,hr=150)
        stats=aggregate([a,b,dict(a,meters=None,seconds=None,hr=None,pace=None)])
        self.assertEqual(stats['sports']['road']['pace'],375)
        self.assertEqual(stats['sports']['road']['hr'],144)
        self.assertEqual(stats['days'],1)
        self.assertIsNone(stats['sports']['trail']['gain'])
        self.assertEqual(analytics([a],date(2024,1,8))['weeks'][-1]['count'],0)
        self.assertFalse(analytics([a,b],date(2024,1,1))['comparisons'])
        self.assertEqual(analytics([a,dict(a,pace=305)],date(2024,1,1))['comparisons'][0]['delta_pace'],-5)

    def test_indicators(self):
        self.r.fetch(reply('Training Load Assessment\n2024-01-01\nShort-Term Load: 12\nLoad Ratio: 1.1'),LOAD,'scheduled')
        self.r.fetch(reply('Running Personal Records\n1 mi: 7:00 (2024-01-01, activity 123)'),PR,'scheduled')
        v=self.get('overview')['indicators']
        self.assertIsNone(v['load']['long_load'])
        self.assertAlmostEqual(v['records'][0]['distance_m'],1609.344)
        self.r.fetch(reply('Heart rate 2024-01-01 (UTC+07:00), 1-minute samples, test\n00:00 88/89+30'+' -'*59),HR,'on_demand',day=date(2024,1,1))
        self.assertEqual(self.db.execute('SELECT count(*),count(source_value) FROM daily_hr_slots').fetchone(),(61,2))
        self.assertEqual(LIFECYCLE[HR][-1],'MOCK_TESTED')
        self.assertEqual(LIFECYCLE[PR][-1],'LIVE_VALIDATED')
