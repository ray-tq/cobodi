"""One COROS public client, one local Windows user. No generic tool executor."""
import base64
import ctypes
import hashlib
import json
import logging
import os
import secrets
import threading
import time
from pathlib import Path
from urllib.parse import urlencode

import httpx
from .coros_evidence import parse_activity, describe

ISSUER = "https://mcpus.coros.com"
RESOURCE = ISSUER + "/mcp"
REDIRECT = "http://127.0.0.1:8765/api/v1/coros/callback"
SCOPE = "mcp.tools offline_access"  # immutable historical registration request
AUTH_SCOPE = SCOPE + " openid"
TOOL = "querySportRecords"
VERSION = "2025-06-18"
# HTTPX INFO includes full URLs. Keep the HTTP stack silent in this local process.
for name in ("httpx", "httpcore"):
    logging.getLogger(name).setLevel(logging.WARNING)


def challenge(verifier):
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).decode().rstrip("=")


def omit_callback(record):
    return "/api/v1/coros/callback" not in record.getMessage()


for logger in ("httpx", "uvicorn.access"):
    logging.getLogger(logger).addFilter(omit_callback)


class Blob(ctypes.Structure):
    _fields_ = [("size", ctypes.c_uint32), ("ptr", ctypes.c_void_p)]


def protect(data, decrypt=False):
    """DPAPI user scope, UI forbidden. Never fall back to plaintext."""
    buf = ctypes.create_string_buffer(data)
    src = Blob(len(data), ctypes.addressof(buf))
    dst = Blob()
    dll = ctypes.windll.crypt32
    fn = dll.CryptUnprotectData if decrypt else dll.CryptProtectData
    if not fn(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(dst)):
        raise OSError("vault unavailable")
    try:
        return ctypes.string_at(dst.ptr, dst.size)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(dst.ptr))


class Vault:
    def __init__(self, folder: Path):
        self.path = folder / "coros.dpapi"

    def read(self):
        if not self.path.exists():
            return {}
        return json.loads(protect(self.path.read_bytes(), True))

    def save(self, value):
        if not value:
            self.path.unlink(missing_ok=True)
            return
        encrypted = protect(json.dumps(value).encode())
        temp = self.path.with_suffix(".new")
        try:
            temp.write_bytes(encrypted)
            os.replace(temp, self.path)
        finally:
            temp.unlink(missing_ok=True)


class Failure(Exception):
    pass


def existing_client(path):
    try:
        metadata = json.loads((path.parent/"coros-registration.json").read_text(encoding="utf8"))
        identifier = path.read_text(encoding="utf8").strip()
        if (identifier and identifier == metadata["client_id"]
                and metadata["client_name"] == "CoachBODI"
                and metadata["redirect_uris"] == [REDIRECT]
                and metadata.get("response_types", ["code"]) == ["code"]
                and set(metadata["grant_types"]) == {"authorization_code","refresh_token"}
                and metadata["token_endpoint_auth_method"] == "none"
                and set(metadata["scope"].split()) == set(AUTH_SCOPE.split())):
            return identifier
    except (KeyError, ValueError, OSError, AttributeError, TypeError):
        pass
    raise Failure("registration_pending")


def granted(body, previous):
    reference = previous["granted"] if previous is not None else AUTH_SCOPE.split()
    raw = body.get("scope", " ".join(reference))
    if not isinstance(raw,str) or not raw or any(not x for x in raw.split(" ")):
        raise Failure("invalid_scope")
    scopes = set(raw.split(" "))
    if not scopes <= set(AUTH_SCOPE.split()) or not scopes <= set(reference):
        raise Failure("unexpected_scope")
    if "mcp.tools" not in scopes:
        raise Failure("insufficient_scope")
    return sorted(scopes), ("reported" if "scope" in body else "inferred_rfc6749")


def checked(response):
    if response.status_code == 401:
        raise Failure("unauthorized")
    if response.status_code == 403:
        raise Failure("forbidden")
    if response.status_code == 429:
        raise Failure("rate_limit")
    if not response.is_success:
        raise Failure("provider_error")


ALLOWED_TOOLS = frozenset({"querySportRecords"})


class ActivityReader:
    def _describe(self, item):
        return describe(item)

    def __init__(self, client, folder):
        self.discovery = {}
        self.audit_file = folder / "coros-audit.jsonl"
        self.client = client

    def _audit(self, name, status):
        safe = name if name in ALLOWED_TOOLS else "unapproved"
        with self.audit_file.open("a",encoding="utf8") as f:
            f.write(json.dumps({"utc":int(time.time()),"tool":safe,"status":status})+"\n")

    def _invoke(self, send, name, arguments):
        if name not in ALLOWED_TOOLS or arguments != {"limit":1}:
            self._audit(name,"denied")
            raise Failure("tool_denied")
        self._audit(name,"started")
        try:
            result = send("tools/call", {"name":name,"arguments":{"limit":1}}, 12)
            if result.get("isError") or not (result.get("content") or result.get("structuredContent")):
                raise Failure("tool_error")
            if not parse_activity(result):
                raise Failure("no_parseable_activity")
        except Exception:
            self._audit(name,"failed")
            raise
        self._audit(name,"success")
        return result

    def read_one(self, token):
        headers = {"Authorization":"Bearer " + token, "Accept":"application/json, text/event-stream"}
        def call(method, params, number=None):
            obj = {"jsonrpc":"2.0", "method":method, "params":params}
            if number is not None:
                obj["id"] = number
            with self.client.stream("POST", RESOURCE, json=obj, headers=headers) as response:
                checked(response)
                if method == "initialize" and "mcp-session-id" in response.headers:
                    headers["Mcp-Session-Id"] = response.headers["mcp-session-id"]
                if number is None:
                    return
                if response.headers.get("content-type","").startswith("text/event-stream"):
                    parts = []
                    for line in response.iter_lines():
                        if line.startswith("data:"):
                            parts.append(line[5:].lstrip())
                        elif not line and parts:
                            answer = json.loads("\n".join(parts))
                            parts.clear()
                            if answer.get("id") == number:
                                break
                    else:
                        raise Failure("invalid_mcp")
                else:
                    answer = json.loads(response.read())
                if (answer.get("id") != number or answer.get("jsonrpc") != "2.0"
                        or "error" in answer or not isinstance(answer.get("result"), dict)):
                    raise Failure("invalid_mcp")
                return answer["result"]

        init = call("initialize", {"protocolVersion":VERSION, "capabilities":{},
                    "clientInfo":{"name":"CoachBODI","version":"0.1"}}, 1)
        if init.get("protocolVersion") not in (VERSION,"2025-03-26","2025-11-25") or "tools" not in init.get("capabilities",{}):
            raise Failure("protocol")
        headers["MCP-Protocol-Version"] = init["protocolVersion"]
        call("notifications/initialized", {})
        params = {}
        names = {}
        self.discovery = {"protocol":init["protocolVersion"],"tools":names,"complete":False}
        for i in range(2,12):
            page = call("tools/list",params,i)
            names.update(self._describe(item) for item in page["tools"])
            if not page.get("nextCursor"):
                self.discovery["complete"] = True
                break
            params = {"cursor":page["nextCursor"]}
        if TOOL not in names:
            raise Failure("tool_missing")
        result = self._invoke(call, TOOL, {"limit":1})
        return init["protocolVersion"], len(names), parse_activity(result)


class Connection:
    def __init__(self, folder, client=None, clock=time.time):
        self.client_id = folder / "coros-client.txt"
        self.vault = Vault(folder)
        self.http = client or httpx.Client(timeout=15, follow_redirects=False, trust_env=False)
        self.clock = clock
        self.lock = threading.RLock()
        self.pending = None
        self.error = ""
        self.reader = ActivityReader(self.http, folder)

    def status(self):
        with self.lock:
            try:
                data = self.vault.read()
                state = "disconnected"
                if data:
                    state = "expired" if data["expires"] <= self.clock() else (
                        "connected" if data.get("verified") else "unverified")
                if self.error and data:
                    state = "error"
                return {"state":state, "registered":self.client_id.is_file(),
                        "error":self.error or ("registration_pending" if not self.client_id.exists()
                        and (self.client_id.parent/"coros-registration.attempt").exists() else ""),
                        "verified_at":data.get("verified"),"refreshed_at":data.get("refreshed_at"),
                        "granted":data.get("granted"),"scope_source":data.get("scope_source"),
                        "activity_schema":data.get("shape"),
                        "protocol":data.get("protocol"), "tools_seen":data.get("tools_seen")}
            except Exception:
                return {"state":"error","registered":False,"error":"vault"}

    def begin(self):
        folder = self.client_id.parent
        if (folder/"coros-client.pending").exists():
            raise Failure("registration_pending")
        if not self.client_id.is_file():
            if (self.client_id.parent/"coros-registration.attempt").exists():
                raise Failure("registration_pending")
            raise Failure("registration_required")
        identifier = existing_client(self.client_id)
        state, verifier, binding = (secrets.token_urlsafe(48) for _ in range(3))
        with self.lock:
            self.pending = (state, verifier, binding, self.clock()+600)
            self.error = ""
        return ISSUER + "/oauth2/authorize?" + urlencode({
            "response_type":"code","client_id":identifier,
            "resource":RESOURCE,"redirect_uri":REDIRECT,"scope":AUTH_SCOPE,"state":state,
            "code_challenge_method":"S256","code_challenge":challenge(verifier)}), binding

    def _exchange(self, form, previous=None):
        resp = self.http.post(ISSUER+"/oauth2/token",data={
            **form, "client_id":self.client_id.read_text().strip(), "resource":RESOURCE})
        if resp.status_code in (400,401):
            raise Failure("reauthorize")
        checked(resp)
        body = resp.json()
        if (body.get("token_type","").lower() != "bearer" or not body.get("access_token")
                or int(body.get("expires_in",0)) <= 0):
            raise Failure("invalid_token")
        scopes, source = granted(body,previous)
        # Never consume or persist an ID token. CoachBODI identity is separate.
        data = {"granted":scopes,"scope_source":source,"access":body["access_token"],"refresh":body.get("refresh_token") or
                (previous or {}).get("refresh"),"expires":int(self.clock())+int(body["expires_in"])}
        if previous:
            # A refresh is not a fresh activity verification.
            for key in ("connection_id","verified","protocol","shape","tools_seen","discovery"):
                if key in previous:
                    data[key] = previous[key]
            data["refreshed_at"] = int(self.clock())
        if not previous:
            data["connection_id"]=secrets.token_hex(16)
        self.vault.save(data)
        return data

    def finish(self, query, cookie):
        with self.lock:
            entry = self.pending
            if (not entry or len(query.getlist("state")) != 1
                    or not secrets.compare_digest(query["state"].encode(),entry[0].encode())
                    or not secrets.compare_digest((cookie or "").encode(),entry[2].encode())):
                raise Failure("invalid_state")
            self.pending = None
            if self.clock() >= entry[3]:
                raise Failure("timeout")
            if ("error" in query or len(query.getlist("code")) != 1 or not query.get("code")
                    or query.get("iss",ISSUER) != ISSUER):
                raise Failure("invalid_callback")
            self._exchange({"grant_type":"authorization_code","redirect_uri":REDIRECT,
                            "code":query["code"],"code_verifier":entry[1]})
            self.verify()

    def refresh_only(self):
        """Explicit renewal, without issuing a data-tool call."""
        with self.lock:
            previous = self.vault.read()
            if not previous.get("refresh") or not previous.get("granted"):
                raise Failure("reauthorize")
            existing_client(self.client_id)
            granted({"scope":" ".join(previous["granted"])},None)
            data = self._exchange({"grant_type":"refresh_token",
                                   "refresh_token":previous["refresh"]},previous)
            if self.vault.read() != data:
                raise Failure("vault")
            self.error = ""

    def verify(self):
        with self.lock:
            data = self.vault.read()
            if not data:
                raise Failure("reauthorize")
            granted({"scope":" ".join(data.get("granted",[]))},None)
            refreshed = False
            def refresh():
                nonlocal refreshed
                if refreshed or not data.get("refresh"):
                    raise Failure("reauthorize")
                refreshed = True
                return self._exchange({"grant_type":"refresh_token","refresh_token":data["refresh"]}, data)
            if data.get("expires",0) <= self.clock()+30:
                data = refresh()
            try:
                proto,count,shape = self.reader.read_one(data["access"])
            except Failure as exc:
                if str(exc) != "unauthorized":
                    raise
                data = refresh()
                proto,count,shape = self.reader.read_one(data["access"])
            self.vault.save(dict(data,verified=int(self.clock()),protocol=proto,tools_seen=count,shape=shape,discovery=self.reader.discovery))
            self.error = ""

    def disconnect(self):
        with self.lock:
            self.pending = None
            self.reader.discovery = {}
            self.error = ""
            try:
                data = self.vault.read()
                for key in ("refresh","access"):
                    if data.get(key):
                        try:
                            checked(self.http.post(ISSUER+"/oauth2/revoke",data={
                                "token":data[key],"token_type_hint":key+"_token",
                                "client_id":self.client_id.read_text().strip()}))
                        except Exception:
                            self.error = "revoke_unconfirmed"
            finally:
                self.vault.save({})
