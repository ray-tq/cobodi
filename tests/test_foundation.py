import sqlite3
import unittest
import struct
from dataclasses import replace
from foundation.imports import FileAdapter, migrate
from foundation.contracts import Metric, Outcome, Reading
from foundation.policy import Snapshot, ResearchCase, evaluate, revalidate, route, VERSION

CSV = b"external_id,sport,start_utc,duration_s,distance_m\n1,run,2026-01-01T00:00:00Z,100,400\n"


def synthetic_fit():
    from fitdecode.utils import compute_crc
    definition = bytes([64,0,0,18,0,4,2,4,134,5,1,0,8,4,134,9,4,134])
    data = definition + struct.pack("<BIBII", 0, 1000000000, 1, 100000, 40000)
    raw = struct.pack("<BBHI4s", 12, 16, 100, len(data), b".FIT") + data
    return raw + struct.pack("<H", compute_crc(raw))


class Foundation(unittest.TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        self.a = FileAdapter(db, "a")
        self.b = FileAdapter(db, "b")
        with db:
            db.executemany("INSERT INTO subjects VALUES(?)", [("a",), ("b",)])

    def test_isolation_and_cutoff(self):
        self.assertEqual(self.a.ingest(CSV, "csv", 1800000000), 1)
        self.assertEqual(self.a.ingest(CSV, "csv", 1800000001), 0)
        self.assertFalse(self.b.history(1900000000))
        self.assertFalse(self.a.history(1799999999))
        self.assertEqual(len(self.a.history(1800000000)), 1)
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE sessions SET owner='b'")
        self.db.rollback()
        self.assertEqual(self.b.ingest(CSV, "csv", 1800000000), 1)
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone(), (1,))

    def test_invalid(self):
        for bad in (CSV.replace(b"100,", b"-1,"), CSV.replace(b"Z,", b","), CSV.replace(b"400", b"nan")):
            with self.assertRaises((ValueError, sqlite3.IntegrityError)):
                self.a.ingest(bad, "csv", 1)
        self.assertFalse(self.db.execute("SELECT * FROM imports").fetchall())

    def test_fit(self):
        raw = synthetic_fit()
        self.a.ingest(raw, "fit", 1900000000)
        self.assertEqual(self.a.history(1900000000)[0][3:5], (100, 400))
        import fitdecode
        with self.assertRaises(fitdecode.FitCRCError):
            self.b.ingest(raw[:-1] + bytes([raw[-1] ^ 1]), "fit", 1900000000)

        self.assertFalse(self.b.history(1900000000))

    def test_safety(self):
        s = Snapshot(1, False, False, True, True)
        self.assertEqual(evaluate(s, "increase").status, "Allow")
        for change in (dict(pain=None), dict(fresh=False), dict(reviewed=False)):
            self.assertEqual(evaluate(replace(s, **change), "heat").status, "Needs Assessment")
        self.assertEqual(revalidate(lambda: replace(s, pain=True), "increase", 1, VERSION).reason, "PAIN")
        self.assertEqual(revalidate(lambda: s, "increase", 0, VERSION).status, "Block")
        self.assertEqual(revalidate(lambda: 1/0, "increase", 1, VERSION).reason, "POLICY_ERROR")
        self.assertEqual(evaluate(s, "force").status, "Block")

    def test_replay(self):
        sample = Reading("weather", "station", "v1", 10, 12, 20, 30)
        self.assertEqual([sample.at(i) for i in (9,11,12,20)], [None,None,30,None])
        self.assertIsNone(replace(sample, observed_at=18).at(15))
        self.assertIsNone(replace(sample, missing_reason="gap").at(15))

    def test_outcomes(self):
        row = Outcome("H", "v1", "P", {"phase":"base"}, 0.9,
                      (Metric("time","s",100,90,5,90),), (), 20, ("s1",), "low",
                      "improved", "reassess", ("pain",))
        with self.assertRaises(ValueError):
            replace(row, adherence=None)
        replace(row, adherence=None, result="inconclusive")

    def test_modes(self):
        cases = [
            ResearchCase("hidden", "future humid race, stable training", False, True, False, "opportunity"),
            ResearchCase("unseen", "new shift schedule, no anomaly", False, False, True, "opportunity"),
            ResearchCase("empty-kb", "persistent unexplained late fade", True, False, False, "problem"),
            ResearchCase("negative", "stable, no new context", False, False, False, ""),
        ]
        for case in cases:
            modes = route(anomaly=case.anomaly,event=case.event,due=case.due,remaining=2,duplicate=False)
            self.assertEqual(modes, (case.expected,) if case.expected else ())
        for budget, duplicate in [(0,False),(2,True)]:
            self.assertFalse(route(anomaly=True,event=True,due=True,remaining=budget,duplicate=duplicate))

