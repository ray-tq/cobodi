import os
from pathlib import Path
import sqlite3
from contextlib import closing
import tempfile
import unittest
from unittest.mock import patch

import httpx
from cryptography.exceptions import InvalidTag
from fastapi.testclient import TestClient
from backend.app import create_app
from backend.private_access import COOKIE,LinuxVault,TTL

HOST="demo.example.ts.net"
OWNER="owner@example.invalid"
BASE="https://"+HOST
API="/api/v1/overview"


@unittest.skipUnless(os.name=="posix","requires POSIX permissions")
class Private(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name).resolve()
        self.keys=root/"keys"
        self.state=root/"state"
        for folder in (self.keys,self.state):
            folder.mkdir(mode=0o700)
        for name in ("vault","login"):
            path=self.keys/name
            path.write_bytes(os.urandom(32))
            path.chmod(0o600)
        self.data={"key":(self.keys/"login").read_bytes().hex()}
        self.enterContext(patch.dict(os.environ,COBODI_MODE="private",COBODI_HOST=HOST,
            COBODI_STATE=str(self.state),COBODI_OWNER=OWNER,CREDENTIALS_DIRECTORY=str(self.keys),
            COBODI_SYNC_OWNER="mac"))
        self.headers={"tailscale-user-login":OWNER,"x-forwarded-proto":"https","Origin":BASE}
        self.app=create_app()
        self.c=self.client(self.app)

    def client(self,app,peer="127.0.0.1"):
        return self.enterContext(TestClient(app,base_url=BASE,client=(peer,5000),
            headers=self.headers,follow_redirects=False))

    def login(self):
        r=self.c.post("/login",data=self.data)
        self.assertEqual(r.status_code,303)
        for part in ("Secure","HttpOnly","SameSite=strict","Path=/"):
            self.assertIn(part,r.headers["set-cookie"])
        return self.c.cookies.get(COOKIE)

    def test_authorization(self):
        for path in (API,"/api/v1/health","/api/v1/activity/list","/api/v1/sync/center"):
            self.assertEqual(self.c.get(path).status_code,401)
        token=self.login()
        self.assertEqual(self.c.get(API).status_code,200)
        for key in ("host","origin","tailscale-user-login","x-forwarded-proto"):
            self.assertEqual(self.c.get(API,headers={key:"other.invalid"}).status_code,403)
        self.assertEqual(self.c.get(API,headers={"cookie":COOKIE+"=bad"}).status_code,401)
        self.assertEqual(self.c.post("/logout",headers={"origin":"https://other.invalid"}).status_code,403)
        self.assertEqual(self.c.post("/logout").status_code,303)
        self.assertEqual(self.c.get(API,headers={"cookie":COOKIE+"="+token}).status_code,401)
        with patch.dict(os.environ,COBODI_OWNER="other@example.invalid"):
            with self.assertRaises(ValueError):
                create_app()

    def test_expiry_and_throttle(self):
        for i in range(6):
            self.assertEqual(self.c.post("/login",data={"key":"invalid"}).status_code,429 if i==5 else 401)
        other=self.client(create_app())
        self.c=other
        token=self.login()
        self.assertEqual(self.client(create_app()).get(API,headers={"cookie":COOKIE+"="+token}).status_code,401)
        self.assertEqual(self.client(create_app(),"192.0.2.1").get(API).status_code,403)
        self.c.headers.pop("origin")
        self.assertEqual(self.c.post("/logout").status_code,403)

    def test_clock(self):
        from backend.private_access import Access
        clock=[0]
        original=Access.__init__
        def init(obj,*args):
            original(obj,*args,clock=lambda:clock[0])
        with patch.object(Access,"__init__",init):
            self.c=self.client(create_app())
        self.login()
        clock[0]=TTL
        self.assertEqual(self.c.get(API).status_code,401)

    def test_fence(self):
        self.login()
        for route in ("sync/recent","history/start","coros/connect","protection/restore"):
            self.assertEqual(self.c.post("/api/v1/"+route).status_code,403)
        self.assertEqual(self.c.get("/api/v1/coros/callback").status_code,403)
        with self.assertRaises(httpx.ConnectError):
            self.app.state.coros.http.get("https://example.invalid/")
        for field,value in (("COBODI_MODE","cloud"),("COBODI_MODE","local"),("COBODI_HOST","*"),("COBODI_SYNC_OWNER","cloud")):
            with patch.dict(os.environ,{field:value}),self.assertRaises(ValueError):
                create_app()
        for app in [self.app,create_app()]:
            self.assertTrue(app.state.sync.paused)
            self.assertEqual(app.state.sync.budget,48)
            with closing(sqlite3.connect(self.state/"personal.db")) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM request_ledger").fetchone(),(0,))
            if app is not self.app:
                app.state.coros.http.close()

    def test_vault(self):
        key=self.keys/"vault"
        value={"synthetic":os.urandom(32).hex()}
        v=self.app.state.coros.vault
        v.save(value)
        self.assertNotIn(value["synthetic"].encode(),v.path.read_bytes())
        self.assertEqual(LinuxVault(self.state,key,OWNER).read(),value)
        with self.assertRaises(InvalidTag):
            LinuxVault(self.state,key,"other").read()
        with patch("os.replace",side_effect=OSError),self.assertRaises(OSError):
            v.save({"synthetic":"new"})
        self.assertEqual(v.read(),value)
        raw=v.path.read_bytes()
        v.path.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
        with self.assertRaises(InvalidTag):
            v.read()
        v.save({})
        self.assertFalse(v.path.exists())
        key.chmod(0o644)
        with self.assertRaises(ValueError):
            create_app()
        key.unlink()
        with self.assertRaises(FileNotFoundError):
            create_app()

    def test_release_and_recovery(self):
        from scripts.private_runtime import generate,inspect_state,snapshot,unit
        from backend.protection import Protection
        from backend.private_access import credential
        keys=self.keys.parent/"offline"
        generate(keys)
        with self.assertRaises(FileExistsError):
            generate(keys)
        sha="a"*40
        self.assertIn("/opt/cobodi/"+sha,unit(sha))
        with self.assertRaises(ValueError):
            unit("develop")
        with closing(sqlite3.connect(self.state/"personal.db")) as db,db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("INSERT INTO provider_connections(owner,connection_id) VALUES ('local','fixture')")
            db.executemany("""INSERT INTO request_ledger(owner,connection_id,request_id,method,status,priority)
                VALUES ('local','fixture',?,'querySportRecords','ok',3)""",[(str(i),) for i in range(48)])
        name=snapshot(self.state,keys/"archive")
        info=inspect_state(self.state,sha)
        self.assertEqual((info["health"],info["background_24h"],info["worker"]),("ok",48,"fenced"))
        self.assertTrue(info["latest_archive"])
        guard=Protection(self.state/"personal.db")
        password=credential(keys/"archive").hex()
        with closing(sqlite3.connect(guard.path)) as db,db:
            db.execute("INSERT INTO display_settings VALUES ('local','UTC',1)")
        guard.inspect(name,password)
        guard.inspect(name,password,True)
        with closing(sqlite3.connect(guard.path)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM display_settings").fetchone(),(0,))
        self.assertEqual(self.client(create_app()).get(API).status_code,401)
        self.assertEqual(inspect_state(self.state,sha)["background_24h"],48)

    def test_private_http(self):
        from threading import Thread
        import socket
        import uvicorn
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            url="http://127.0.0.1:"+str(sock.getsockname()[1])
            server=uvicorn.Server(uvicorn.Config(create_app(),access_log=False,proxy_headers=False,log_level="error"))
            thread=Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
            thread.start()
            try:
                import time
                for _ in range(200):
                    if server.started:
                        break
                    time.sleep(.05)
                self.assertTrue(server.started)
                with httpx.Client(base_url=url,trust_env=False,headers={**self.headers,"host":HOST}) as c:
                    self.assertEqual(c.get(API).status_code,401)
                    res=c.post("/login",data=self.data)
                    self.assertEqual(res.status_code,303)
                    cookie=COOKIE+"="+res.cookies[COOKIE]
                    self.assertEqual(c.get("/api/v1/health",headers={"cookie":cookie}).json()["schema"],7)
                    if Path("web/out/index.html").exists():
                        self.assertEqual(c.get("/",headers={"cookie":cookie}).status_code,200)
            finally:
                server.should_exit=True
                thread.join(10)
            self.assertFalse(thread.is_alive())
