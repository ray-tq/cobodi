import json
import unittest
import test_typed as base
from backend.contract import clock, numeric, running_contract
from backend.ingest import LIST,LAP,SUMMARY,Failure,measures


class Contract(unittest.TestCase):
    setUp=base.Typed.setUp

    def test_semantics(self):
        self.assertEqual(clock('28:04:05.25'),101045.25)
        self.assertNotIn('duration_s',measures('Duration: 12:45',100))
        self.assertNotIn('pace_s_km',measures('Moving Average Pace: 4:32 /km',100))
        for bad in ('0:60','1:60:00','-1:20'):
            with self.assertRaises(Failure):
                clock(bad)
        for bad in (True,-1,'-1','inf',float('nan')):
            with self.assertRaises(Failure):
                numeric(bad)

    def test_scoped_pair(self):
        aid=self.a.fetch(base.response(base.INDEX),LIST,"sync")[0]
        self.a.fetch(base.response("Workout Time: 12:30\nDistance: 1.50 km\nAverage Pace: 8:20 /km\nElevation Gain / Loss: 14 m / 8 m\nAerobic TE: 2.4"),SUMMARY,"sync",aid)
        a=dict(lapIndex='1',distance='50000',time='250',avgPace='500',totalLength=250,stepType='warm up')
        b=dict(lapIndex=2,distance=100000,time=500,avgPace=500,totalLength=750)
        total=dict(lapIndex=1,distance=150000,time=750,avgPace=500)
        groups=[dict(type=2,laps=[[a],[b]]),dict(type=-1,laps=[total])]
        self.assertFalse(running_contract(groups,300,1500,500))
        self.assertFalse(running_contract(groups,100,800,500))
        self.a.fetch(base.response(dict(labelId="001",sportType=100,lapGroups=groups)),LAP,"enrich",aid)
        rows=[json.loads(r[0]) for r in self.db.execute("SELECT extension FROM activity_laps ORDER BY group_no,lap_no")]
        from backend.quality import paired_complete
        context=dict(code=100,summary_m=1500,summary_pace=500)
        items=[(0,1,rows[0]),(0,2,rows[1]),(1,1,rows[2])]
        self.assertTrue(paired_complete(context,items))
        for corrupt in (items[:-1],items[1:],items+items[-1:]):
            self.assertFalse(paired_complete(context,corrupt))
        for changed in (dict(code=300),dict(omitted_lap=True),dict(summary_m=1600)):
            self.assertFalse(paired_complete({**context,**changed},items))
        self.assertEqual(sum(r["meters"] for r in rows if not r["aggregate"]),1500)
        self.assertEqual([r["step"] for r in rows],["warmup","lap","lap"])
        self.assertEqual(self.db.execute("SELECT workout_s,gain_m,json_extract(units,'$.summary_v2.aerobic') FROM activity_summaries").fetchone(),(750,14,2.4))

    def test_analytical_boundaries(self):
        from backend.quality import report
        row=dict(sport="road",source="COROS",summary="persisted",detail="partial",
                 laps="partial",adjusted=305,has_lap_time=3,known_lap_time=2,candidate=False)
        data=report([row,dict(row,candidate=True),dict(row,sport="strength")])
        self.assertEqual(data["road"]["effort"]["semantics_unverified"],1)
        self.assertEqual(data["road"]["adjusted"]["verified"],1)
        self.assertEqual(data["road"]["lap_duration"]["partial"],1)
        self.assertEqual(data["strength"]["pace"]["applicable"],0)
