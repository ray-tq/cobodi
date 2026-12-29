import unittest
from datetime import date
from decimal import Decimal
import test_intelligence as fixture
from foundation.analytics import Analysis
from backend.intelligence import LocalAnalytics


class Running(unittest.TestCase):
    setUp = fixture.Baseline.setUp
    ingest = fixture.Baseline.ingest
    run_metric = fixture.Baseline.run_metric

    def result(self, query):
        with self.db:
            if not self.db.in_transaction:
                self.db.execute("BEGIN")
            return self.engine.analyze("activity.elapsed_pace", query, LocalAnalytics(self.a, synthetic=True))

    def test_reference(self):
        self.ingest()
        self.ingest(fixture.base.INDEX.replace("001 sport","002 sport").replace("1.25 km","750 m").replace("1704071000","1704067800"))
        self.ingest(fixture.base.INDEX.replace("001 sport","003 sport").replace("1.25 km","0 m"))
        self.ingest(fixture.base.INDEX.replace("001 sport","004 sport").replace("1.25 km","1 mi"))
        # Independent arithmetic from the original fixture, including non-pace rows.
        self.assertEqual(self.run_metric("count").value,4)
        self.assertEqual(self.run_metric("elapsed").value,3800*3+600)
        self.assertAlmostEqual(self.run_metric("meters").value,2000,delta=.01)
        expected = Decimal(4400)/(Decimal("1.25")+Decimal(".75"))
        pace=self.run_metric("elapsed_pace")
        self.assertAlmostEqual(pace.value,float(expected),delta=.1)
        self.assertEqual(pace.coverage.valid,2)
        self.assertIn("potential_duplicate_ids",pace.flags)
        self.assertIn("unit_unverified",pace.flags)
        self.assertIn("nonpositive_pace_input",pace.flags)
        self.assertTrue(pace.source and pace.formula and pace.definition)
        single=self.result(Analysis("road", fixture.DAY, fixture.DAY,activity_id=pace.references[0][0]))
        self.assertEqual(single.coverage.valid,1)
        self.assertIn(single.value,(3040,800))
        self.assertEqual(self.run_metric("elapsed_pace","trail").readiness,"UNSUPPORTED")

    def test_missing(self):
        self.ingest(fixture.base.INDEX.replace("Distance: 1.25 km",""))
        self.assertIn("missing",self.run_metric("meters").flags)
        self.db.execute("UPDATE activity_revisions SET units='{}'")
        self.assertIn("missing_or_unverified_measure",self.run_metric("elapsed_pace").flags)

    def test_revision(self):
        self.ingest()
        self.ingest(fixture.base.INDEX.replace("1.25 km","2 km"))
        pace=self.run_metric("elapsed_pace")
        self.assertEqual((pace.value,len(pace.references),pace.references[0][1]),(1900,1,2))

    def test_calendar(self):
        self.assertEqual(Analysis.calendar("road",date(2024,2,1),"month").last,date(2024,2,29))
        self.assertEqual(Analysis.calendar("road",date(2025,1,1),"week").first,date(2024,12,30))
        self.db.execute("UPDATE display_settings SET zone='America/New_York'")
        # UTC 04:59 and 05:00 straddle local midnight before spring-forward.
        for i,t in enumerate([1710046740,1710046800,1730611800,1730615400]):
            self.ingest(fixture.base.INDEX.replace("001 sport",f"00{i+1} sport").replace("1704067200",str(t)).replace("1704071000",str(t+600)))
        for d,n in [(date(2024,3,9),1),(date(2024,3,10),1),(date(2024,11,3),2)]:
            q=Analysis.calendar("road",d,"day")
            self.assertEqual(self.result(q).coverage.valid,n)
        self.assertEqual(self.result(Analysis.calendar("road",date(2024,3,10),"week")).coverage.valid,2)
        self.assertEqual(self.result(Analysis.calendar("road",date(2024,11,2),"month")).coverage.valid,2)

    def test_sql(self):
        from scripts.check_running import compare
        from zoneinfo import ZoneInfo
        self.ingest()
        self.db.execute("BEGIN")
        self.db.execute("PRAGMA query_only=ON")
        self.assertEqual(compare(self.db,fixture.DAY,fixture.DAY,ZoneInfo("UTC")),"PASS")
