import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.app import create_app
from foundation.models import Usage

URL = "http://127.0.0.1:8765"
HEADERS = {"Origin":URL, "X-CoachBODI":"1"}


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)/"test.sqlite3"
        self.app = create_app(self.path)
        self.client = TestClient(self.app, base_url=URL)

    def test_restart(self):
        c = self.client
        self.assertEqual(c.get("/api/v1/health").json(),{"status":"ok","schema":7,"live_ai":False})
        before = c.get("/api/v1/overview").json()
        self.assertEqual(before["settings"]["mode"],"free")
        self.assertEqual(before["activities"],[])
        self.assertEqual(before["coros"],"disconnected")
        config = dict(mode="local",enabled=True,provider="ollama",model="offline",features=["chat"])
        self.assertEqual(c.put("/api/v1/settings",json=config,headers=HEADERS).json(),config)
        usage = Usage(123,"mock","offline","chat",1,4,2,None,0,None,"estimated","ok",None)
        self.app.state.gateway.ledger.append(usage)
        second = create_app(self.path)
        state = TestClient(second,base_url=URL).get("/api/v1/overview").json()
        self.assertEqual(state["settings"],config)
        self.assertEqual(state["usage_count"],1)
        self.assertEqual(second.state.gateway.ledger,[usage])
        self.assertFalse(second.state.gateway.providers)

    def test_local_only(self):
        put = self.client.put
        self.assertEqual(put("/api/v1/settings",json={}).status_code,403)
        for invalid in ({"mode":"free","enabled":True},{"features":["invalid"]},
                        {"mode":"local","provider":"gemini"},{"api_key":"invalid"}):
            self.assertEqual(put("/api/v1/settings",json=invalid,headers=HEADERS).status_code,422)

    def test_import(self):
        raw = b"external_id,sport,start_utc,duration_s,distance_m\ns1,run,2020-01-01T00:00:00Z,600,1000\n"
        for expected in (1,0):
            r = self.client.post("/api/v1/imports/csv",content=raw,headers=HEADERS)
            self.assertEqual(r.json(),{"count":expected})
        self.assertEqual(len(self.client.get("/api/v1/overview").json()["activities"]),1)
        self.assertEqual(self.client.post("/api/v1/imports/fit",content=b"bad",headers=HEADERS).status_code,422)