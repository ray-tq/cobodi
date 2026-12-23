from pathlib import Path
from tempfile import TemporaryDirectory
import unittest, os
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
from backend import platform_store as platform
from backend.app import create_app
from scripts.portable import archive_app, transfer
from scripts.activity_fixture import seed


class Continuity(unittest.TestCase):
    def test_mock_keychain(self):
        db={}
        store=Mock()
        store.get_password.side_effect=lambda s,u:db.get((s,u))
        store.set_password.side_effect=lambda s,u,v:db.update({(s,u):v})
        with patch.object(platform.sys,"platform","darwin"),patch.object(platform,"keychain",return_value=store):
            data=os.urandom(32)
            sealed=platform.protect(data)
            self.assertNotIn(data,sealed)
            self.assertEqual(platform.protect(sealed,True),data)
            with self.assertRaises(OSError):
                platform.protect(b"windows-dpapi",True)
            db.clear()
            with self.assertRaises(OSError):
                platform.protect(sealed,True)
            store.set_password.side_effect=OSError()
            with self.assertRaises(OSError):
                platform.protect(data)

    def test_paths(self):
        with patch.dict(os.environ,{},clear=True),patch.object(Path,"home",return_value=Path("home")),patch.object(platform.sys,"platform","darwin"):
            self.assertEqual(platform.profile(),Path("home/Library/Application Support/CoachBODI"))
            self.assertNotEqual(platform.vault_name(),"coros.dpapi")

    def test_isolated_transfer(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            app=create_app(root/"original.db")
            seed(app)
            p=app.state.sync.protection
            password=os.urandom(24).hex()
            source=p.folder(p.options())/p.backup(password)
            dest=root/"new"
            self.assertFalse(transfer(source,password,dest,lambda *_:False))
            self.assertFalse(dest.exists())
            with patch("backend.protection.protect",side_effect=AssertionError):
                self.assertTrue(transfer(source,password,dest,lambda i,n:n>0))
            with self.assertRaises(ValueError):
                transfer(source,password,dest,lambda *_:True)
            c=TestClient(archive_app(dest),base_url="http://127.0.0.1")
            self.addCleanup(c.close)
            self.assertGreater(c.get("/api/v1/activity/coverage").json()["count"],0)
            self.assertEqual(c.post("/api/v1/sync/recent").status_code,403)
            self.assertEqual(c.get("/api/v1/coros/callback").status_code,403)
            self.assertFalse(list(dest.glob("coros*")))
