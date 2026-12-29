import unittest
from collections import Counter
from datetime import date
from pathlib import Path

import test_typed as base
from backend.contract import flatten
from backend.ingest import LIST, Ingest, measures, SUMMARY
from backend.intelligence import LocalAnalytics
from backend.quality import normalize
from foundation.metrics import METRICS, METRIC_VERSION, _inventory
from foundation.analytics import Analysis, CAPABILITIES, gate, LIMITED, SHORT, PENDING, ABSENT
from foundation.skills import Engine, REGISTRY
from foundation.typed import now, upgrade_read, upgrade_history, upgrade_quality

DAY = date(2024, 1, 1)


class Contracts(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(len(METRICS), len(list(_inventory())))
        self.assertGreaterEqual(len(METRICS), 40)
        for m in METRICS.values():
            self.assertTrue(m.description and m.unit and m.sports and m.evidence and m.limitation)
            self.assertEqual(m.version, METRIC_VERSION)
        self.assertEqual(len({METRICS[k].name for k in ("seconds","moving","elapsed")}), 3)
        self.assertFalse(REGISTRY["activity.meters"].requires_ai)

    def test_units(self):
        m = METRICS["meters"]
        self.assertEqual(normalize(m,"road",m.source,1.25,"km"), (1250,"verified"))
        for source in ("other/querySportRecords/records-v1", "COROS/queryActivityDetail/records-v1",
                       "COROS/querySportRecords/records-v2"):
            self.assertEqual(normalize(m,"road",source,1,"km")[1],"semantics_unverified")
        for value, flag in [(None,"missing"),(0,"verified"),(float("nan"),"parser_rejected")]:
            self.assertEqual(normalize(m,"swim",m.source,value,"m")[1],flag)
        self.assertEqual(normalize(m,"strength",m.source,0,"m")[1],"not_applicable")
        self.assertEqual(normalize(m,"road",m.source,1,"?")[1],"unit_unverified")
        self.assertEqual(normalize(METRICS["power"],"road",m.source,100,"?")[1],"adapter_unsupported")

    def test_time_and_laps(self):
        values = measures("Workout Time: 1:00:00 | Moving Time: 1:05:00",100,SUMMARY)
        self.assertEqual((values["workout_s"],values["moving_s"]),(3600,3900))
        self.assertIsNone(METRICS["seconds"].source)
        self.assertIsNone(METRICS["moving"].source)
        self.assertEqual(list(flatten([{"laps":[[1,2]]},{"type":"total","laps":[3]}])),[1,2])

    def test_ceiling(self):
        text = Path("docs/READINESS.md").read_text(encoding="utf8")
        self.assertEqual(Counter(r.ceiling for r in CAPABILITIES.values()),
                         {LIMITED:1, SHORT:6, PENDING:3, ABSENT:4})
        for name, rule in CAPABILITIES.items():
            self.assertIn(name+" · "+rule.ceiling,text)
            self.assertEqual(gate(name,100),rule.ceiling)
        self.assertEqual(gate("Running power",0,["unit_unverified"]),"BLOCKED BY QUALITY")
        self.assertEqual(gate("Long-run progression",1),SHORT)
        for name in ("Strength and Core","HR drift and aerobic decoupling","Individual intensity profile"):
            self.assertEqual(gate(name,0),ABSENT)


class Baseline(unittest.TestCase):
    def setUp(self):
        base.Typed.setUp(self)
        for migration in (upgrade_read,upgrade_history,upgrade_quality):
            migration(self.db)
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO display_settings VALUES('local','UTC',0)")
        self.engine = Engine(None,None,now)

    def ingest(self, text=base.INDEX, scope=None):
        (scope or self.a).fetch(base.response(text),LIST,"sync")

    def run_metric(self, key, sport="road", day=DAY, age=None, scope=None):
        before = self.db.total_changes
        with self.db:
            if not self.db.in_transaction:
                self.db.execute("BEGIN")
            result = self.engine.analyze("activity."+key,Analysis(sport,day,day,age),
                                         LocalAnalytics(scope or self.a,synthetic=True))
        self.assertEqual(self.db.total_changes,before)
        self.assertEqual(self.engine.trace[-1][-1],())
        self.assertEqual(result.origin,"synthetic")
        return result

    def test_revisions_isolation(self):
        self.ingest()
        self.ingest(base.INDEX.replace("1.25 km","2 km"))
        self.ingest(base.INDEX.replace("1.25 km","2 km"))
        self.ingest(scope=self.b)
        other = Ingest.create(self.db,"local")
        self.ingest(scope=other)
        self.assertEqual(self.run_metric("count").value,1)
        r = self.run_metric("meters")
        self.assertEqual((r.value,r.unit,r.references[0][1]),(2000,"m",2))
        self.assertEqual(self.run_metric("meters",scope=other).value,1250)
        self.assertEqual(self.run_metric("elapsed").value,3800)
        with self.assertRaises(PermissionError):
            self.run_metric("count",scope=self.b)
        with self.db:
            self.db.execute("UPDATE provider_connections SET active=0")
        with self.assertRaises(PermissionError):
            self.run_metric("count")

    def test_partial(self):
        self.ingest(base.INDEX.replace("Duration: 1:02:03 | ","").replace("1.25 km","0 m"))
        self.ingest(base.INDEX.replace("001 sport","002 sport").replace("1.25 km","999 unknown"))
        r = self.run_metric("meters")
        self.assertEqual((r.value,r.coverage.valid,r.coverage.missing),(0,1,1))
        self.assertTrue(r.coverage.gaps)
        self.assertEqual(r.readiness,LIMITED)
        self.assertEqual(r.coverage.enrichment_complete,0)
        self.assertEqual(self.run_metric("elapsed").value,7600)

    def test_sports_and_calendar(self):
        self.ingest(base.INDEX.replace("sportType: 100","sportType: 300"))
        self.assertEqual(self.run_metric("meters","swim").value,1250)
        self.assertEqual(self.run_metric("meters","strength").readiness,"UNSUPPORTED")
        self.assertIsNone(self.run_metric("meters").value)
        self.db.execute("UPDATE display_settings SET zone='America/New_York'")
        self.assertIsNone(self.run_metric("count","swim").value)
        self.assertEqual(self.run_metric("count","swim",date(2023,12,31)).value,1)

    def test_conflict_freshness(self):
        self.ingest()
        self.db.execute("UPDATE activities SET persisted_ms=persisted_ms-5000")
        self.assertIn("stale",self.run_metric("meters",age=100).flags)
        self.db.execute("UPDATE activity_revisions SET elapsed_s=1,units='{}'")
        for key,flag in (("elapsed","conflict"),("meters","unit_unverified")):
            result = self.run_metric(key)
            self.assertIsNone(result.value)
            self.assertEqual(result.readiness,"BLOCKED BY QUALITY")
            self.assertIn(flag,result.flags)

    def test_scans_are_not_enrichment(self):
        from backend import history
        self.ingest()
        job = history.load(self.db,self.a.key)
        job["scanned"] = [[str(DAY),str(DAY)]]
        history.save(self.db,self.a.key,job)
        result = self.run_metric("count")
        self.assertFalse(result.coverage.gaps)
        self.assertIn("not_enriched",result.flags)
        self.assertEqual(result.coverage.valid,1)
        job.update(scanned=[],truncated=[[str(DAY),str(DAY)]])
        history.save(self.db,self.a.key,job)
        self.assertIn("potential_truncation",self.run_metric("count").flags)

    def test_source_and_range(self):
        self.ingest()
        self.db.execute("UPDATE activity_revisions SET parser=9")
        self.assertIn("semantics_unverified", self.run_metric("meters").flags)
        self.db.execute("UPDATE request_ledger SET status='failed'")
        self.assertIn("retrieval_failed",self.run_metric("elapsed").flags)
        with self.assertRaises(ValueError):
            self.run_metric("count",age=-1)
