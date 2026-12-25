"""Single-owner private preview. No provider access, public listener or sync worker."""
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import parse_qs
import hashlib
import json
import os
import re
import secrets
import sqlite3
import stat
import time

import httpx
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from starlette.responses import HTMLResponse, RedirectResponse, Response

COOKIE="__Host-cobodi"
TTL=1800
HEADER=b"COBODI-LINUX-1"


def private(path,folder=False):
    info=path.lstat()
    if (path.resolve()!=path.absolute() or info.st_uid!=os.geteuid()
            or info.st_mode & 0o077 or not (stat.S_ISDIR if folder else stat.S_ISREG)(info.st_mode)
            or (not folder and info.st_nlink!=1)):
        raise ValueError("unsafe storage")
    return path


def credential(path):
    private(path.parent,True)
    value=private(path).read_bytes()
    if len(value)!=32:
        raise ValueError("invalid credential")
    return value


def persist(path,data):
    folder=private(path.parent,True)
    if data is None:
        path.unlink(missing_ok=True)
    else:
        with NamedTemporaryFile(dir=folder,delete=False) as stream:
            tmp=Path(stream.name)
            try:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
                os.replace(tmp,path)
            finally:
                tmp.unlink(missing_ok=True)
    fd=os.open(folder,os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class LinuxVault:
    def __init__(self,folder,key,owner):
        self.path=private(folder,True)/"sealed"
        if key.resolve().is_relative_to(folder.resolve()):
            raise ValueError("separate key required")
        self.key=key
        self.aad=HEADER+owner.encode()
        credential(key)

    def read(self):
        if not self.path.exists():
            return {}
        raw=private(self.path).read_bytes()
        if not raw.startswith(HEADER):
            raise ValueError("invalid vault")
        payload=raw[len(HEADER):]
        return json.loads(AESGCM(credential(self.key)).decrypt(payload[:12],payload[12:],self.aad))

    def save(self,value):
        data=None
        if value:
            nonce=os.urandom(12)
            data=HEADER+nonce+AESGCM(credential(self.key)).encrypt(nonce,json.dumps(value).encode(),self.aad)
        persist(self.path,data)


def offline(request):
    raise httpx.ConnectError("provider disabled")


class BrowserSession:
    cookie=COOKIE

    async def authorize(self,r,next_handler,origin):
        h=r.headers
        path=r.url.path
        now=self.clock()
        if r.method=="POST" and h.getlist("origin")!=[origin]:
            return Response(status_code=403)
        if path=="/login" and r.method=="GET":
            return HTMLResponse('<form method="post"><label>COBODI <input type="password" name="key" required></label><button>Login</button></form>')
        if path=="/login" and r.method=="POST":
            if h.get("content-type")!="application/x-www-form-urlencoded" or not re.fullmatch(r"[1-9][0-9]?",h.get("content-length","")):
                return Response(status_code=400)
            form=parse_qs((await r.body()).decode("ascii","replace"),max_num_fields=4)
            now=self.clock()
            if now<self.block:
                return Response(status_code=429)
            if not secrets.compare_digest(form.get("key",[""])[0].encode(),self.secret.encode()):
                self.attempts+=1
                if self.attempts>=5:
                    self.block=now+300
                    self.attempts=0
                return Response(status_code=401)
            self.attempts=0
            self.session=secrets.token_urlsafe(32)
            self.until=now+TTL
            response=RedirectResponse("/",303)
            response.set_cookie(self.cookie,self.session,secure=True,httponly=True,samesite="strict",max_age=TTL)
            return response
        if not self.session or now>=self.until or not secrets.compare_digest(r.cookies.get(self.cookie,"").encode(),self.session.encode()):
            return RedirectResponse("/login",303) if path=="/" else Response(status_code=401)
        if path=="/logout" and r.method=="GET":
            return HTMLResponse('<form method="post"><button>Logout</button></form>')
        if path=="/logout" and r.method=="POST":
            self.session=None
            response=RedirectResponse("/login",303)
            response.delete_cookie(self.cookie,secure=True,httponly=True,samesite="strict")
            return response
        if r.method!="GET" or (path.startswith("/api/v1/coros") and path!="/api/v1/coros/status"):
            return Response(status_code=403)
        return await next_handler(r)

class Access(BrowserSession):
    def __init__(self,host,owner,login,clock=time.monotonic):
        if not re.fullmatch(r"[a-z0-9-]{1,63}\.[a-z0-9-]{1,63}\.ts\.net",host):
            raise ValueError("private host required")
        if not re.fullmatch(r"[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+",owner):
            raise ValueError("owner required")
        self.host,self.owner,self.clock=host,owner,clock
        self.secret=credential(login).hex()
        self.until=self.block=0
        self.session=None
        self.attempts=0

    async def handle(self,r,next_handler):
        h=r.headers
        origin="https://"+self.host
        if (not r.client or r.client.host!="127.0.0.1" or h.getlist("host")!=[self.host]
                or h.getlist("tailscale-user-login")!=[self.owner]
                or h.getlist("x-forwarded-proto")!=["https"]
                or h.getlist("origin") not in ([],[origin])):
            return Response(status_code=403)
        return await self.authorize(r,next_handler,origin)


def prepare(folder,keys,host,owner):
    access=Access(host,owner,keys/"login")
    vault=LinuxVault(folder,keys/"vault",owner)
    if secrets.compare_digest(access.secret,credential(keys/"vault").hex()):
        raise ValueError("distinct credentials required")
    vault.read()
    db=folder/"personal.db"
    binding=hashlib.sha256(owner.encode()).digest()
    marker=folder/"owner"
    if marker.exists() or db.exists():
        if private(marker).read_bytes()!=binding:
            raise ValueError("owner mismatch")
        private(db)
        with closing(sqlite3.connect(db)) as con:
            if (con.execute("PRAGMA user_version").fetchone()!=(7,)
                    or con.execute("SELECT id FROM subjects").fetchall()!=[("local",)]
                    or con.execute("PRAGMA quick_check").fetchone()!=("ok",)):
                raise ValueError("incompatible database")
    else:
        persist(marker,binding)
    return db,access,vault
