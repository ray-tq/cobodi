from contextlib import closing
from pathlib import Path
import os, sqlite3, tempfile, threading, unittest
from unittest.mock import patch
from backend.app import create_app
from backend.protection import Protection, check
from cryptography.exceptions import InvalidTag


class Backup(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path=Path(d.name)/"synthetic.db"
        self.p=create_app(self.path).state.sync.protection
        self.pw=os.urandom(24).hex()
        self.db=sqlite3.connect(self.path)
        self.addCleanup(self.db.close)

    def change(self,zone):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO display_settings VALUES ('local',?,1)",(zone,))

    def zone(self):
        return self.db.execute("SELECT zone FROM display_settings").fetchone()[0]

    def test_verify_restore_restart(self):
        self.change("UTC")
        n=self.p.backup(self.pw)
        self.change("Asia/Tokyo")
        with self.assertRaises(ValueError):
            self.p.inspect(n,self.pw,True)
        self.p.inspect(n,self.pw)
        result=self.p.inspect(n,self.pw,True)
        self.assertEqual(self.zone(),"UTC")
        restarted=create_app(self.path).state.sync.protection
        self.assertEqual(len(restarted.history()["items"]),2)
        restarted.inspect(result["safety"],self.pw)

    def test_tamper(self):
        n=self.p.backup(self.pw)
        with self.assertRaises(InvalidTag):
            self.p.inspect(n,self.pw+'x')
        path=self.p.folder(self.p.options())/n
        path.write_bytes(path.read_bytes()[:-1])
        with self.assertRaises(InvalidTag):
            self.p.inspect(n,self.pw)

    def test_wrong_owner(self):
        n=self.p.backup(self.pw)
        with self.db:
            self.db.execute("INSERT INTO provider_connections(owner,connection_id) VALUES('local','simulation')")
        with self.assertRaises(ValueError):
            self.p.inspect(n,self.pw)

    def test_interrupted(self):
        self.change("UTC")
        n=self.p.backup(self.pw)
        self.change("Asia/Tokyo")
        self.p.inspect(n,self.pw)
        def fail_after_swap(db):
            if db.execute("PRAGMA database_list").fetchone()[2]:
                raise RuntimeError()
            check(db)
        with patch("backend.protection.check",fail_after_swap),self.assertRaises(RuntimeError):
            self.p.inspect(n,self.pw,True)
        self.assertEqual(self.zone(),"Asia/Tokyo")

    def test_wal_concurrent(self):
        self.db.execute("PRAGMA journal_mode=WAL")
        self.change("UTC")
        self.db.execute("BEGIN IMMEDIATE")
        self.db.execute("UPDATE display_settings SET zone='Asia/Tokyo'")
        n=self.p.backup(self.pw)
        self.db.commit()
        self.p.inspect(n,self.pw)
        self.p.inspect(n,self.pw,True)
        self.assertEqual(self.zone(),"UTC")

    def test_retention(self):
        self.p.configure(dict(auto=False,folder="test",daily=1,weekly=0))
        for i in range(2):
            self.p.backup(self.pw,"daily")
        manual=self.p.backup(self.pw)
        with self.assertRaises(ValueError):
            self.p.clean([manual])
        self.p.clean([i["name"] for i in self.p.history()["items"] if i["expired"]])
        self.assertEqual(len(self.p.history()["items"]),2)

    def test_separation_and_compatibility(self):
        self.path.with_suffix(".dpapi").write_bytes(os.urandom(32))
        with self.db:
            self.db.execute("INSERT INTO preferences(owner,config) VALUES('local',?)",('{"access_token":"synthetic"}',))
        with self.assertRaises(ValueError):
            self.p.backup(self.pw)
        self.db.execute("PRAGMA user_version=8")
        with self.assertRaises(ValueError):
            self.p.backup(self.pw)

    def test_migrate_copy(self):
        v6,=self.path.parent.glob('*.pre007-*.bak')
        with closing(sqlite3.connect(v6)) as db,db:
            db.execute("INSERT OR IGNORE INTO subjects VALUES('local')")
        n=Protection(v6).backup(self.pw)
        self.assertEqual(self.p.inspect(n,self.pw)["schema"],6)
        self.p.inspect(n,self.pw,True)
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone()[0],7)
