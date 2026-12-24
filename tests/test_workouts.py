import unittest
import test_sync as base
from backend.workouts import context
from backend.readmodel import unified
import sqlite3


class Workout(unittest.TestCase):
    setUp=base.SyncTests.setUp
    activate=base.SyncTests.activate
    server=base.SyncTests.server

    def test_context(self):
        a=dict(sport='road',meters=2000,seconds=700,moving=600,pace=350,elapsed=800)
        self.assertEqual(context(a),dict(basis='moving',seconds=600,pace=300))
        for k in ['tempo','interval','hill']:
            self.assertEqual(context(dict(a,workout_type=k))['pace'],350)
        for k in ['simulation','race']:
            b=dict(a,workout_type=k)
            self.assertEqual(context(b)['pace'],400)
            self.assertIsNone(context(dict(b,meters=0))['pace'])
            self.assertIsNone(context(dict(b,elapsed=None))['seconds'])
        self.assertEqual(context(dict(a,moving=None))['basis'],'activity')

    def test_local_override(self):
        self.s.tick()
        path='/api/v1/activity/'
        def item():
            return self.client.get(path+'list').json()['items'][0]
        uid=item()['id']
        def set_type(k):
            return self.client.post(path+'item/'+uid+'/workout?kind='+k,headers=self.headers)
        self.assertIsNone(item()['workout_type'])
        self.assertEqual(set_type('unknown').status_code,422)
        for k in ('other','easy','race',''):
            self.assertEqual(set_type(k).status_code,200)
            self.s.tick()
            self.assertEqual(item()['workout_type'],k or None)
            db=self.s.store.connect()
            db.row_factory=sqlite3.Row
            self.assertEqual(unified(db,self.r.key)[0]['workout_type'],k or None)
            db.close()
        self.assertEqual(self.client.get('/api/v1/overview').status_code,200)
        self.activate('b')
        self.assertEqual(set_type('easy').status_code,404)

    def test_priority_does_not_create_reads(self):
        self.s.tick()
        uid=self.client.get('/api/v1/activity/list').json()['items'][0]['id']
        path='/api/v1/sync/prioritize/'+uid
        before=list(self.calls)
        self.assertTrue(self.client.post(path,headers=self.headers).json()['promoted'])
        self.assertEqual(self.calls,before)
        self.assertEqual(self.db.execute("SELECT priority FROM sync_jobs WHERE trigger_kind='selected'").fetchone(),(3,))
        self.r.enqueue('recent',1,'adaptive')
        self.s.tick()
        self.assertEqual(len(self.calls),len(before)+3)
        self.assertFalse(self.client.post(path,headers=self.headers).json()['promoted'])
        self.activate('b')
        self.assertEqual(self.client.post(path,headers=self.headers).status_code,404)
