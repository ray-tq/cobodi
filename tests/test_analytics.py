import unittest
from datetime import date
from backend.readmodel import aggregate,analytics
from backend.workouts import context
from backend.ingest import LIST
import test_typed as base


class Metrics(unittest.TestCase):
    def test_cohorts(self):
        a=dict(day="2024-02-29",sport="road",seconds=301,meters=1000,hr=120,candidate=False,pace=299,gain=5,workout_type="long")
        b=dict(a,seconds=899,meters=2000,hr=150,workout_type="race",elapsed=940)
        c=dict(a,meters=None,seconds=None,hr=None,load=None)
        rows=[a,b,c,dict(b,sport="swim"),dict(a,candidate=True)]
        for r in rows:
            r['display']=context(r)
        result=aggregate(rows)
        sport=result['sports']['road']
        self.assertEqual((result['days'],result['count'],result['missing_time']),(1,4,1))
        self.assertEqual((sport['pace'],sport['pace_pairs'],sport['longest']),(400,2,2000))
        self.assertEqual(sport['hr'],round((301*120+899*150)/1200,2))
        self.assertEqual(sport['pace_contexts']['elapsed']['pace'],470)
        self.assertIsNone(sport['load'])
        self.assertIsNone(result['sports']['swim']['pace'])
        stats=analytics(rows,date(2024,3,1))
        self.assertEqual(stats['months'][-2]['count'],4)
        self.assertEqual(len(stats['long_runs']['road']),1)


class Revision(unittest.TestCase):
    setUp=base.Typed.setUp
    def test_numeric_equality(self):
        aid=self.a.fetch(base.response(base.INDEX),LIST,'sync')[0]
        self.db.execute("UPDATE activities SET digest=? WHERE activity_id=?",('0'*64,aid))
        self.db.commit()
        self.a.fetch(base.response(base.INDEX),LIST,'sync')
        self.assertEqual(self.a.activity(aid)[2],1)
        self.a.fetch(base.response(base.INDEX.replace('1.25 km','2.00 km')),LIST,'sync')
        self.assertEqual(self.a.activity(aid)[2],2)
