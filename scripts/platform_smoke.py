"""No OAuth or OS secret required."""
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from backend.app import create_app

with TemporaryDirectory() as tmp:
    with TestClient(create_app(Path(tmp)/"test.db"),base_url="http://127.0.0.1") as c:
        assert c.get("/api/v1/health").json()=={"status":"ok","schema":7,"live_ai":False}
        assert c.get("/settings/").status_code==200
        assert c.get("/api/v1/activity/coverage").json()["count"]==0
        assert not c.get("/api/v1/protection").json()["auto"]
        print("PASS loopback API, schema, static export and empty profile")
