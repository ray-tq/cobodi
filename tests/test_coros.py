import hashlib
import json
import secrets
import tempfile
import unittest
from base64 import urlsafe_b64encode
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import httpx
from fastapi.testclient import TestClient
from backend.app import create_app
from backend.coros import AUTH_SCOPE, ISSUER, REDIRECT, RESOURCE, SCOPE, TOOL, Vault

BASE = 'http://127.0.0.1:8765'
PATH = '/api/v1/coros/'
HEADERS = {'Origin':BASE,'X-CoachBODI':'1'}


class CorosTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        # Windows uses actual DPAPI. On other hosts isolate only the OS key store.
        import ctypes
        if not hasattr(ctypes,"windll"):
            from unittest.mock import patch
            blobs={}
            def fake_vault(data,decrypt=False):
                if decrypt:
                    return blobs[data]
                marker=secrets.token_bytes(32)
                blobs[marker]=data
                return marker
            stub=patch("backend.coros.protect",fake_vault)
            stub.start()
            self.addCleanup(stub.stop)
        self.app = create_app(self.folder/'app.db')
        self.conn = self.app.state.coros
        (self.folder/"coros-registration.json").write_text(json.dumps({
            "client_id":"synthetic-client","client_name":"CoachBODI","redirect_uris":[REDIRECT],
            "grant_types":["authorization_code","refresh_token"],"token_endpoint_auth_method":"none",
            "scope":AUTH_SCOPE}))
        self.conn.http.close()
        self.conn.client_id.write_text('synthetic-client')
        self.conn.http = httpx.Client(transport=httpx.MockTransport(self.server))
        self.conn.reader.client = self.conn.http
        self.addCleanup(self.conn.http.close)
        self.now = 10000
        self.conn.clock = lambda: self.now
        self.web = TestClient(self.app,base_url=BASE,follow_redirects=False)
        self.addCleanup(self.web.close)
        self.calls = []
        self.error = 0
        self.bad_refresh = False
        self.secret = secrets.token_hex(24)
        self.refresh = secrets.token_hex(24)
        self.rotation = 0
        self.checks = []
        self.returned_scope = SCOPE
        self.paginate = False

    def server(self,r):
        if r.url.path == '/oauth2/token':
            form = parse_qs(r.content.decode())
            if form['grant_type']==['authorization_code']:
                actual = urlsafe_b64encode(hashlib.sha256(form['code_verifier'][0].encode()).digest()).decode().rstrip('=')
                self.checks.append(actual == self.pkce and form['redirect_uri']==[REDIRECT])
            else:
                self.checks.append(form['refresh_token']==[self.refresh])
                if self.bad_refresh:
                    return httpx.Response(400,json={'error':'invalid_grant'})
                self.rotation += 1
                self.refresh = secrets.token_hex(24)
            return httpx.Response(200,json={'access_token':self.secret,'token_type':'Bearer',
                    'expires_in':120,'refresh_token':self.refresh,'scope':self.returned_scope,'id_token':'untrusted-synthetic'})
        if r.url.path == '/oauth2/revoke':
            self.calls.append('revoke')
            return httpx.Response(200)
        obj = json.loads(r.content)
        name = obj['method']
        self.calls.append(name)
        self.checks.append(str(r.url)==RESOURCE and r.headers.get('authorization')=='Bearer '+self.secret)
        if self.error:
            return httpx.Response(self.error)
        if name == 'initialize':
            result = {'protocolVersion':'2025-06-18','capabilities':{'tools':{}}}
        else:
            self.checks.append(r.headers.get('mcp-session-id')=='synthetic-session')
            if name=='notifications/initialized':
                return httpx.Response(202)
            if name=='tools/list':
                result = {'tools':[{'name':'createWorkout'},{'name':TOOL}]}
                if self.paginate:
                    if 'cursor' in obj['params']:
                        result = {'tools':[{'name':'anotherTool'}]}
                    else:
                        result['nextCursor'] = 'mock-next'
            else:
                self.checks.append(name=='tools/call' and obj['params']=={'name':TOOL,'arguments':{'limit':1}})
                result = {'content':[{'type':'text','text':'1. synthetic-record 2020-01-01\nDuration: 0:10:00'}]}
        msg = {'jsonrpc':'2.0','id':obj['id'],'result':result}
        if name=='tools/list':
            return httpx.Response(200,text='data: '+json.dumps(msg)+'\n\n',headers={'content-type':'text/event-stream'})
        return httpx.Response(200,json=msg,headers={'Mcp-Session-Id':'synthetic-session'})

    def post(self,name):
        return self.web.post(PATH+name,headers=HEADERS)

    def start(self):
        resp = self.post('connect')
        self.assertIn('HttpOnly',resp.headers['set-cookie'])
        args = parse_qs(urlsplit(resp.json()['url']).query)
        self.assertEqual(args['scope'],[AUTH_SCOPE])
        self.assertEqual(args['code_challenge_method'],['S256'])
        self.pkce = args['code_challenge'][0]
        return args['state'][0]

    def callback(self,state,**params):
        resp = self.web.get(REDIRECT,params={'state':state,**params})
        self.assertEqual(resp.status_code,303)
        self.assertEqual(resp.headers['location'],'/settings/')
        return self.web.get(PATH+'status').json()

    def valid(self):
        result = self.callback(self.start(),code='synthetic')
        self.assertEqual(result['state'],'connected',result)
        self.assertTrue(all(self.checks))

    def test_pkce_readonly_and_replay(self):
        state = self.start()
        self.assertEqual(self.callback(state,code='x')['state'],'connected')
        self.assertTrue(all(self.checks))
        self.assertEqual(self.calls,['initialize','notifications/initialized','tools/list','tools/call'])
        self.assertEqual(self.callback(state,code='x')['error'],'invalid_state')
        self.assertEqual(self.calls.count('tools/call'),1)

    def test_invalid_callback(self):
        self.start()
        self.assertEqual(self.callback('wrong',code='x')['error'],'invalid_state')
        self.assertEqual(self.callback(self.start(),error='access_denied')['error'],'invalid_callback')
        self.assertEqual(self.callback(self.start())['error'],'invalid_callback')
        state = self.start()
        self.now += 601
        self.assertEqual(self.callback(state,code='x')['error'],'timeout')
        self.assertFalse(self.calls)

    def test_refresh_and_disconnect(self):
        self.valid()
        self.now += 121
        self.assertEqual(self.conn.status()['state'],'expired')
        self.assertEqual(self.post('verify').json()['state'],'connected')
        self.assertEqual(self.rotation,1)
        self.assertEqual(Vault(self.folder).read()['refresh'],self.refresh)
        self.assertEqual(self.post('disconnect').json()['state'],'disconnected')
        self.assertEqual(self.calls.count('revoke'),2)
        self.assertFalse(self.conn.vault.path.exists())

    def test_redaction_and_free(self):
        with self.assertLogs('httpx',level='INFO') as logs:
            self.valid()
        self.assertNotIn('callback?',str(logs.output))
        body = str(logs.output)+self.web.get(PATH+'status').text+self.web.get('/api/v1/overview').text
        for marker in (self.secret,self.refresh,'synthetic-record'):
            self.assertNotIn(marker,body)
            self.assertNotIn(marker.encode(),self.conn.vault.path.read_bytes())
        self.assertEqual(self.web.get('/api/v1/overview').json()['settings']['mode'],'free')
        self.assertFalse(self.app.state.gateway.ledger)

    def test_unauthorized(self):
        self.assertEqual(self.web.post(PATH+'connect').status_code,403)
        self.error = 401
        self.assertEqual(self.callback(self.start(),code='x')['error'],'unauthorized')
        self.assertEqual(self.rotation,1)
        self.assertEqual(self.calls.count('initialize'),2)

    def test_mcp_error(self):
        self.error = 503
        status = self.callback(self.start(),code='x')
        self.assertEqual(status['state'],'error')
        self.assertIsNone(status['verified_at'])
        self.assertEqual(self.web.get('/api/v1/overview').status_code,200)
        self.assertFalse(self.app.state.gateway.ledger)

    def test_refresh_rejected(self):
        self.valid()
        self.now += 200
        self.bad_refresh = True
        self.assertEqual(self.post('verify').json()['error'],'reauthorize')

    def test_no_registration(self):
        self.conn.client_id.unlink()
        self.assertEqual(self.post('connect').status_code,409)
        self.assertFalse(self.calls)
    def test_deny_default_and_audit(self):
        from backend.coros import Failure
        from unittest.mock import Mock
        send = Mock()
        for name in ("createWorkout","queryUserInfo","unknown",self.secret):
            with self.assertRaisesRegex(Failure,"tool_denied"):
                self.conn.reader._invoke(send,name,{"limit":1})
        with self.assertRaises(Failure):
            self.conn.reader._invoke(send,TOOL,{"limit":2})
        send.assert_not_called()
        self.assertEqual(self.post("tools").status_code,404)
        self.valid()
        raw = self.conn.reader.audit_file.read_text()
        for marker in (self.secret,self.refresh,"synthetic-record"):
            self.assertNotIn(marker,raw)
        rows = [json.loads(line) for line in raw.splitlines()]
        self.assertEqual(rows[-1]["tool"],"querySportRecords")
        self.assertEqual(rows[-1]["status"],"success")
        self.assertEqual([r["status"] for r in rows[:5]],["denied"]*5)
        self.assertTrue(all(set(r)=={"utc","tool","status"} for r in rows))

    def test_quarantine_before_scope_check(self):
        from scripts.register_coros import save_registration
        (self.folder/"coros-registration.json").unlink()
        self.conn.client_id.unlink()
        (self.folder/"coros-registration.attempt").touch()
        self.assertEqual(save_registration(self.folder,{"client_id":"synthetic-id",
            "redirect_uris":[REDIRECT],"token_endpoint_auth_method":"none",
            "scope":SCOPE+" openid"}),1)
        self.assertEqual((self.folder/"coros-client.pending").read_text(),"synthetic-id")
        self.assertFalse(self.conn.client_id.exists())
        self.assertEqual(self.post("connect").json()["error"],"registration_pending")
        self.assertFalse(self.calls)

    def test_provider_scope_mismatch_blocks_mcp(self):
        for scope in (AUTH_SCOPE+" profile", "offline_access", None, ""):
            self.returned_scope = scope
            result = self.callback(self.start(), code="fixture")
            self.assertIn(result["error"],("invalid_scope","unexpected_scope","insufficient_scope"))
            self.assertFalse(self.calls)
            self.assertFalse(self.conn.vault.path.exists())

    def test_tool_inventory_pagination_and_minimal_read(self):
        self.paginate = True
        self.valid()
        data = Vault(self.folder).read()
        self.assertNotIn('untrusted-synthetic',json.dumps(data))
        self.assertEqual(self.calls.count("tools/list"),2)
        self.assertEqual(self.calls.count("tools/call"),1)
        self.assertEqual(len(data["discovery"]["tools"]),3)
        self.assertTrue(data["discovery"]["complete"])
        self.assertEqual(data["scope_source"],"reported")
        self.assertEqual(data["shape"],"text")

    def test_scope_source_and_refresh_escalation(self):
        from backend.coros import granted, Failure
        self.assertEqual(granted({},None),(sorted(AUTH_SCOPE.split()),"inferred_rfc6749"))
        prev = {"granted":["mcp.tools"]}
        self.assertEqual(granted({},prev)[0],prev["granted"])
        with self.assertRaises(Failure):
            granted({"scope":AUTH_SCOPE},prev)

    def test_response_type_explicitly_incompatible(self):
        path = self.folder/"coros-registration.json"
        path.write_text(json.dumps(dict(json.loads(path.read_text()),response_types=["token"])))
        self.assertEqual(self.post("connect").json()["error"],"registration_pending")
        self.assertFalse(self.conn.pending)

    def test_activity_response_schema(self):
        from backend.coros_evidence import parse_activity
        for text in ("Error", "Sport Records (0 records)", "1. Run 2020-13-60"):
            self.assertIsNone(parse_activity({"content":[{"type":"text","text":text}]}))
        self.assertEqual(parse_activity({"structuredContent":{"records":[{"sportType":100,"date":"2020-01-01"}]}}),"structured")

    def test_discovery_pins_endpoints(self):
        from scripts.activate_coros import validate_discovery
        meta = dict(issuer=ISSUER,authorization_endpoint=ISSUER+"/oauth2/authorize",
                    token_endpoint=ISSUER+"/oauth2/token",grant_types_supported=["authorization_code"],
                    response_types_supported=["code"],code_challenge_methods_supported=["S256"],
                    token_endpoint_auth_methods_supported=["none"])
        resource = dict(resource=RESOURCE,authorization_servers=[ISSUER],scopes_supported=AUTH_SCOPE.split())
        validate_discovery(meta,resource)
        for field in ("issuer","token_endpoint","authorization_endpoint","response_types_supported"):
            with self.assertRaises(ValueError):
                validate_discovery(dict(meta,**{field:"unexpected"}),resource)


    def test_refresh_only_does_not_call_tools(self):
        self.valid()
        self.now += 9
        state = self.post("refresh").json()
        self.assertEqual(state["verified_at"],10000)
        self.assertEqual(state["refreshed_at"],10009)
        self.assertEqual(self.rotation,1)
        self.assertEqual(self.calls.count("tools/call"),1)
        self.assertEqual(Vault(self.folder).read()["refresh"],self.refresh)
