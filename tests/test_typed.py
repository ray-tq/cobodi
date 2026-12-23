import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from backend.app import Store
from backend.ingest import Ingest, LIST, SUMMARY, DETAIL, LAP, HR, PR, LOAD, POLICY, Failure, records
from foundation.imports import migrate
from foundation.typed import upgrade, restore_copy, check

INDEX = """1. Synthetic 2024-01-01
Duration: 1:02:03 | Distance: 1.25 km
Average Pace: 5:01 /km
labelId: 001 sportType: 100 startTimestamp: 1704067200 endTimestamp: 1704071000"""


def response(value):
    def mock(name,args):
        if isinstance(value,str):
            return {"content":[{"type":"text","text":value}]}
        return {"structuredContent":value}
    return mock


class Typed(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"example.db"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        migrate(self.db)
        self.db.executescript(Path("migrations/002_app.sql").read_text(encoding="utf8"))
        with self.db:
            self.db.executemany("INSERT INTO subjects VALUES(?)",[("local",),("other",)])
            self.db.execute("""INSERT INTO preferences VALUES('local','{"mode":"free"}')""")
        self.backup = upgrade(self.db)
        from foundation.typed import upgrade_sync
        upgrade_sync(self.db)
        self.a = Ingest.create(self.db,"local")
        self.b = Ingest.create(self.db,"other")

    def test_read_upgrade_backup(self):
        from foundation.typed import upgrade_read
        self.a.fetch(response(INDEX),LIST,"sync")
        upgrade_read(self.db)
        upgrade_read(self.db)
        check(self.db)
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone(),(5,))
        self.assertEqual(self.db.execute("SELECT count(*) FROM activities").fetchone(),(1,))
        backup,=self.path.parent.glob("*.pre005-*.bak")
        target=self.path.with_suffix(".v4")
        restore_copy(backup,target)
        old=sqlite3.connect(target)
        self.addCleanup(old.close)
        self.assertEqual(old.execute("PRAGMA user_version").fetchone(),(4,))
        for table in ("preferences","activities","provider_connections"):
            sql="SELECT * FROM "+table
            self.assertEqual(old.execute(sql).fetchall(),self.db.execute(sql).fetchall())

    def test_recovery(self):
        self.assertIsNone(upgrade(self.db))
        target = self.path.with_suffix(".restored")
        restore_copy(self.backup,target)
        db = sqlite3.connect(target)
        self.addCleanup(db.close)
        db.execute("PRAGMA foreign_keys=ON")
        self.assertEqual(db.execute("PRAGMA user_version").fetchone(),(2,))
        with patch("foundation.typed.apply",side_effect=[None,ValueError("test")]):
            with self.assertRaises(ValueError):
                upgrade(db)
        self.assertEqual(db.execute("PRAGMA user_version").fetchone(),(2,))
        self.assertEqual(db.execute("SELECT config FROM preferences").fetchall(),self.db.execute("SELECT config FROM preferences").fetchall())
        check(db)
        self.assertEqual(Store(self.path).read().mode.value,"free")

    def test_scope(self):
        aid = self.a.fetch(response(INDEX),LIST,"sync")[0]
        bid = self.b.fetch(response(INDEX),LIST,"sync")[0]
        self.assertNotEqual(aid,bid)
        with self.assertRaises(PermissionError):
            Ingest(self.db,"other",self.a.key[1])
        with self.assertRaises(Failure):
            self.b.arguments(SUMMARY,"sync",aid)
        self.a.remove()
        self.assertEqual(self.b.activity(bid)[0],"001")
        self.assertEqual(self.db.execute("SELECT count(*) FROM activity_revisions").fetchone(),(1,))
        check(self.db)

    def test_revisions(self):
        for data in [INDEX,INDEX,INDEX.replace("1.25","2.50")]:
            aid = self.a.fetch(response(data),LIST,"sync")[0]
        self.a.fetch(response("No records"),LIST,"sync")
        self.assertEqual(self.a.activity(aid)[2],2)
        self.assertEqual(self.db.execute("SELECT distance_m,duration_s,elapsed_s,pace_s_km FROM activity_revisions ORDER BY revision").fetchall(),
                         [(1250,3723,3800,301),(2500,3723,3800,301)])
        self.assertEqual(self.db.execute("SELECT count(*) FROM outbox").fetchone(),(2,))

    def test_permissions(self):
        self.assertEqual(len(POLICY),7)
        for name in ("downloadActivityFitFiles","queryRoutes","saveWeight","queryTrainingSchedule",HR):
            with self.assertRaises(PermissionError):
                self.a.fetch(None,name,"sync")
        with self.assertRaises(Failure):
            self.a.arguments(LIST,"sync",limit=21)

    def test_summary_detail_laps(self):
        aid = self.a.fetch(response(INDEX),LIST,"sync")[0]
        self.a.fetch(response("Average Heart Rate: 130 bpm | Average Power: 200 W | Average Speed: 18 km/h"),SUMMARY,"sync",aid)
        self.a.fetch(response("Moving Time: 0:12:01 | Elevation Gain: 23 m"),DETAIL,"enrich",aid)
        self.assertEqual(self.db.execute("SELECT hr_bpm,power_w,speed_m_s FROM activity_summaries").fetchone(),(130,200,5))
        self.assertEqual(self.db.execute("SELECT moving_s,gain_m FROM activity_details").fetchone(),(721,23))
        lap = dict(lapIndex=1,distance=10,time=1.5)
        sample = dict(labelId="001",sportType=100,lapGroups=[dict(laps=[lap])])
        self.a.fetch(response(sample),LAP,"enrich",aid)
        lap.update(startTimestamp=1704067200,endTimestamp=1704081000)
        with self.assertRaises(Failure):
            self.a.fetch(response(sample),LAP,"enrich",aid)
        self.assertEqual(self.db.execute("SELECT source_time FROM activity_laps").fetchone(),(1.5,))

    def test_intelligence(self):
        self.a.fetch(response("2024-01-01 Training Load: 17"),LOAD,"scheduled")
        self.a.fetch(response("5 km: 20:00"),PR,"scheduled")
        self.a.fetch(response("1704067200 120 bpm\n1704067260 - bpm"),HR,"on_demand",day=date(2024,1,1))
        self.assertEqual(self.db.execute("SELECT load_points FROM training_snapshots").fetchone(),(17,))
        self.assertEqual(self.db.execute("SELECT distance_m,duration_s FROM personal_records").fetchone(),(5000,1200))
        self.assertEqual(self.db.execute("SELECT hr_bpm FROM samples ORDER BY at_s").fetchall(),[(120,),(None,)])

    def test_invalid_list_window(self):
        for window in (date.today(), (date(2020,1,1),date.today()),(date.today(),date(2020,1,1))):
            with self.assertRaises(Failure):
                self.a.arguments(LIST,"sync",day=window)

    def test_invalid(self):
        aid = self.a.fetch(response(INDEX),LIST,"sync")[0]
        for name,purpose in POLICY.items():
            with self.assertRaises(Failure):
                self.a.fetch(response("secret_invalid"),name,purpose,aid,date(2024,1,1) if name==HR else None)
        self.assertEqual(self.db.execute("SELECT count(*) FROM request_ledger WHERE status='failed'").fetchone(),(7,))
        self.assertNotIn("secret_invalid",str(self.db.execute("SELECT * FROM request_ledger").fetchall()))
        self.assertNotIn("pace_s_km",records(INDEX.replace("100 start","300 start"))[0])

    def test_lease(self):
        job=self.a.enqueue("recent",1,"active")
        self.assertEqual(job,self.a.enqueue("recent",0,"manual"))
        self.assertEqual(self.a.claim("worker",1),(job,1))
        self.assertIsNone(self.a.claim("other",2))
        self.assertEqual(self.a.claim("other",60002),(job,2))
        with self.assertRaises(PermissionError):
            self.a.finish(job,1,"worker",60003,100,"verified")
        self.a.finish(job,2,"other",60004,200,"verified")
        self.assertEqual(self.db.execute("SELECT watermark_s FROM sync_checkpoints").fetchone(),(200,))

    def test_live_harness_offline(self):
        import httpx
        import json
        from scripts.verify_typed import Verification
        from backend.coros import Connection
        def server(req):
            obj=json.loads(req.content)
            m=obj["method"]
            if m=="initialize":
                result=dict(protocolVersion="2025-06-18",capabilities={"tools":{}})
            elif m=="notifications/initialized":
                return httpx.Response(202)
            elif m=="tools/list":
                result=dict(tools=[dict(name=k) for k in (LIST,SUMMARY,DETAIL,LAP)])
            else:
                name=obj["params"]["name"]
                result=response(INDEX if name==LIST else "Average Heart Rate: 140 bpm")(None,None)
                if name==LAP:
                    result={"structuredContent":dict(labelId="001",sportType=100,lapGroups=[dict(laps=[dict(lapIndex=0)])])}
            return httpx.Response(200,json=dict(jsonrpc="2.0",id=obj["id"],result=result))
        with httpx.Client(transport=httpx.MockTransport(server)) as client:
            probe=Verification(Connection(self.path.parent,client),self.path.parent,self.a)
            hashes={LIST:"2b53706a4ca0",SUMMARY:"54dc05d1e239",DETAIL:"269fc7d5a3f1",LAP:"1da1d7592ef8"}
            probe._describe=lambda item:(item["name"],dict(read_only_hint=True,schema_sha256=hashes[item["name"]]))
            probe.read_one("synthetic")
            self.assertEqual(len(probe.results),7)
            self.assertEqual(self.db.execute("SELECT count(*) FROM request_ledger").fetchone(),(7,))

    def test_budget_revocation(self):
        self.assertTrue(self.a.reserve("background",0,49,None,1))
        self.a.settle("background",0,49,100)
        self.assertFalse(self.a.reserve("background",0,1,None,10))
        self.assertFalse(self.a.reserve("background",0,2,50,101))
        self.assertEqual(self.b.budget("background",0),(0,0,None))
        with self.db:
            self.db.execute("UPDATE provider_connections SET active=0")
        with self.assertRaises(PermissionError):
            self.a.fetch(response(INDEX),LIST,"sync")

    def test_atomic_and_failed_detail(self):
        aid=self.a.fetch(response(INDEX),LIST,"sync")[0]
        collision=INDEX.replace("1704067200","1704067201")
        with self.assertRaises(Failure):
            self.a.fetch(response(INDEX.replace("1.25","1.50")+"\n"+collision),LIST,"sync")
        self.assertEqual(self.a.activity(aid)[2],1)
        with self.assertRaises(Failure):
            self.a.fetch(response("unsupported"),DETAIL,"enrich",aid)
        self.assertEqual(self.db.execute("SELECT detail_state FROM activities").fetchone(),("failed",))

    def test_transactional_ddl_failure(self):
        target=self.path.with_suffix(".testrollback")
        restore_copy(self.backup,target)
        db=sqlite3.connect(target)
        self.addCleanup(db.close)
        db.execute("PRAGMA foreign_keys=ON")
        from foundation.typed import apply
        def fail_real(conn):
            apply(conn)
            if conn is db:
                raise ValueError("after DDL")
        with patch("foundation.typed.apply",side_effect=fail_real):
            with self.assertRaises(ValueError):
                upgrade(db)
        self.assertEqual(db.execute("PRAGMA user_version").fetchone(),(2,))
        self.assertIsNone(db.execute("SELECT 1 FROM sqlite_master WHERE name='activities'").fetchone())

    def test_planning_diagnosis_offline(self):
        from scripts.extended_discovery import planning_diagnostic
        for data,outcome in [([],"empty_library"),([{}],"missing_identifier"),
                ("opaque","unsupported_structure"),([{"planId":"A-09"}],"legacy_parser_defect"),
                ([{"planId":123}],"numeric_supported")]:
            self.assertEqual(planning_diagnostic(data,"planId"),outcome)

    def test_hour_slots_require_zone(self):
        data="2024-01-01 UTC+07:00 bpm\n03:00 "+"100/110+20 "+" ".join(["-"]*59)
        self.a.fetch(response(data),HR,"on_demand",day=date(2024,1,1))
        self.assertEqual(self.db.execute("SELECT count(*),count(hr_bpm) FROM samples").fetchone(),(61,2))
        with self.assertRaises(Failure):
            self.a.fetch(response(data.replace("UTC+07:00","")),HR,"on_demand",day=date(2024,1,1))
