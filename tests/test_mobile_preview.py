from pathlib import Path
import secrets
import tempfile
import unittest
from fastapi.testclient import TestClient
from scripts.mobile_preview import Demo,preview


class MobilePreview(unittest.TestCase):
    def test_isolation(self):
        with tempfile.TemporaryDirectory() as folder:
            secret=secrets.token_hex(10)
            host="192.168.0.20"
            phone="192.168.0.21"
            origin="https://"+host+":8843"
            access=Demo(host,phone,8843,secret)
            app=preview(Path(folder),access)
            self.assertTrue(app.state.sync.stop.is_set())
            self.assertTrue(app.state.coros.http.is_closed)
            self.assertEqual(app.state.sync.store.path.parent,Path(folder))
            with TestClient(app,base_url=origin,client=(phone,5000),follow_redirects=False) as c:
                api="/api/v1/activity/calendar"
                self.assertEqual(c.get(api).status_code,401)
                self.assertEqual(c.get(api,headers={"host":"other.invalid"}).status_code,403)
                self.assertEqual(c.post("/login",data={"key":secret}).status_code,403)
                self.assertEqual(c.post("/login",data={"key":secret},headers={"origin":origin}).status_code,303)
                r=c.get(api)
                self.assertEqual(set(r.json()["demoProfiles"]),{"A","B"})
                self.assertEqual(r.headers["cache-control"],"no-store")
                self.assertNotIn("access-control-allow-origin",r.headers)
                self.assertEqual(c.get("/fixture-insert").status_code,403)
                self.assertEqual(c.get("/api/v1/coros/callback").status_code,403)
                self.assertEqual(c.post("/api/v1/sync/recent",headers={"origin":origin}).status_code,403)
                self.assertEqual(c.get(api,headers={"origin":"https://other.invalid"}).status_code,403)
                with TestClient(app,base_url=origin,client=(host,4000)) as wrong:
                    self.assertEqual(wrong.get("/login",headers={"x-forwarded-for":phone}).status_code,403)
                self.assertEqual(c.post("/logout",headers={"origin":origin}).status_code,303)
                self.assertEqual(c.get(api).status_code,401)
            access=Demo(host,phone,8843,secret)
            with TestClient(app,base_url="http://"+host+":8843",client=(phone,4000)) as plain:
                self.assertEqual(plain.get("/login").status_code,403)

    def test_refuse_public(self):
        for host,phone in [("0.0.0.0","192.168.1.1"),("192.168.1.1","203.0.113.1"),
                           ("192.168.1.2","192.168.1.2"),("127.0.0.1","192.168.1.2")]:
            with self.assertRaises(ValueError):
                Demo(host,phone,8843,secrets.token_hex(12))
