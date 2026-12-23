"""Encrypted, account-bound snapshots for one loopback process."""
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, re, sqlite3, threading, time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from fastapi import HTTPException, Request
from foundation.typed import check
from .coros import protect

VERSION = "0.1.0-alpha.1"
MAGIC = b"COBODI1\0"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT = dict(folder="backups", daily=7, weekly=4, auto=False)


def atomic(path, data):
    tmp = path.with_suffix(".tmp."+os.urandom(8).hex())
    with tmp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def key(password, salt):
    if not isinstance(password, str) or not 12 <= len(password) <= 256:
        raise ValueError()
    return Scrypt(salt=salt, length=32, n=2**17, r=8, p=1).derive(password.encode())


def identity(db):
    return (db.execute("SELECT id FROM subjects ORDER BY id").fetchall(),
            db.execute("SELECT owner,connection_id,active FROM provider_connections ORDER BY 1,2").fetchall())


def schema(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


def layout(db):
    return db.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY 1,2").fetchall()


def validate(db):
    check(db)
    if schema(db) not in (6,7) or identity(db)[0] != [('local',)]:
        raise ValueError()
    for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'"):
        columns = db.execute("SELECT name FROM pragma_table_info(?)",(table,))
        if any(re.search(r'(?i)password|secret|api_key|access_token|refresh_token|private_key|credential|authorization', c) for c, in columns):
            raise ValueError()
    # Reject secret-bearing text even in generic JSON columns. Vault files are never opened.
    for sql in db.iterdump():
        if re.search(r'(?i)Bearer\s+\S+|"(?:access_token|refresh_token|client_secret|api_key|password|authorization)"\s*:|sk-[\w-]{16,}|-----BEGIN .*PRIVATE KEY',sql):
            raise ValueError()


class Protection:
    def __init__(self, path):
        self.path = path
        self.config = path.with_suffix(".protection.json")
        self.lock = threading.RLock()
        self.failed = False
        self.pending = None
        self.next_check = 0

    def options(self):
        return json.loads(self.config.read_text()) if self.config.exists() else DEFAULT.copy()

    def folder(self, opt):
        name = opt["folder"]
        if not re.fullmatch("[A-Za-z0-9_-]{1,48}",name):
            raise ValueError()
        target = self.path.parent/"protection"/name
        if target.resolve() != self.path.parent.resolve()/"protection"/name:
            raise ValueError()
        return target

    def configure(self, body):
        opt = {k:body[k] for k in DEFAULT}
        self.folder(opt)
        if not (1 <= opt["daily"] <= 365 and 0 <= opt["weekly"] <= 52 and type(opt["auto"]) is bool):
            raise ValueError()
        if opt["auto"]:
            password = body["password"]
            key(password,os.urandom(16))
            opt["wrapped"] = protect(password.encode()).hex()
        atomic(self.config,json.dumps(opt).encode())
        self.next_check = 0

    def history(self):
        opt = self.options()
        rows = []
        days, weeks = set(), set()
        for path in sorted(self.folder(opt).glob("*.cobak"),reverse=True):
            m = re.fullmatch(r"(\d{8}T\d{6})-v([67])-(daily|manual|safety|migration)-[0-9a-f]{16}\.cobak",path.name)
            if not m or path.is_symlink():
                continue
            stamp, ver, kind = m.groups()
            dt = datetime.strptime(stamp,"%Y%m%dT%H%M%S")
            expired = False
            if kind == "daily":
                d,w = dt.date(),dt.isocalendar()[:2]
                expired = not ((d not in days and len(days)<opt["daily"]) or (w not in weeks and len(weeks)<opt["weekly"]))
                days.add(d)
                weeks.add(w)
            rows.append(dict(name=path.name,size=path.stat().st_size,expired=expired,kind=kind,
                             timestamp=dt.isoformat()+"Z",schema=int(ver)))
        return dict(**{k:opt[k] for k in DEFAULT},items=rows,failed=self.failed,version=VERSION)

    def backup(self,password,kind="manual"):
        with self.lock, closing(sqlite3.connect(self.path)) as live, closing(sqlite3.connect(":memory:")) as snap:
            live.backup(snap,pages=128)
            validate(snap)
            snap.execute("VACUUM")
            raw = bytearray(snap.serialize())
            # A deserialized standalone snapshot must not expect a companion WAL.
            raw[18:20] = b"\x01\x01"
            folder = self.folder(self.options())
            folder.mkdir(parents=True,exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
            name = f"{stamp}-v{schema(snap)}-{kind}-{os.urandom(8).hex()}.cobak"
            salt, nonce = os.urandom(16), os.urandom(12)
            payload = AESGCM(key(password,salt)).encrypt(nonce,VERSION.encode()+b"\0"+raw,name.encode()+MAGIC)
            atomic(folder/name,MAGIC+salt+nonce+payload)
            return name

    def automatic(self,migration=False):
        if not migration and time.monotonic()<self.next_check:
            return
        self.next_check = time.monotonic()+900
        with self.lock:
            opt = self.options()
            if not opt["auto"]:
                return
            today = datetime.now(timezone.utc).strftime("%Y%m%d")
            if migration or not any(x["name"].startswith(today) and x["kind"]=="daily" for x in self.history()["items"]):
                self.backup(protect(bytes.fromhex(opt["wrapped"]),True).decode(),"migration" if migration else "daily")
            self.failed = False

    def inspect(self,name,password,restore=False):
        with self.lock, closing(sqlite3.connect(self.path)) as live, closing(sqlite3.connect(":memory:")) as snap:
            item = next(i for i in self.history()["items"] if i["name"]==name)
            data = (self.folder(self.options())/name).read_bytes()
            if data[:8]!=MAGIC:
                raise ValueError()
            plain = AESGCM(key(password,data[8:24])).decrypt(data[24:36],data[36:],name.encode()+MAGIC)
            version,raw = plain.split(b"\0",1)
            if version.decode()!=VERSION:
                raise ValueError()
            snap.deserialize(raw)
            snap.execute("PRAGMA trusted_schema=OFF")
            if schema(snap)!=item["schema"]:
                raise ValueError()
            # Only operate on authenticated files created locally.
            snap.execute("PRAGMA trusted_schema=ON")
            validate(snap)
            if schema(snap)==6:
                snap.executescript((ROOT/"migrations/007_quality.sql").read_text())
            if schema(live)!=7 or layout(snap)!=layout(live) or identity(snap)!=identity(live):
                raise ValueError()
            count = snap.execute("SELECT count(*) FROM activities").fetchone()[0]
            digest = hashlib.sha256(data).digest()
            if not restore:
                self.pending=(digest,time.monotonic()+300)
                return dict(count=count,version=VERSION,schema=item["schema"])
            if not self.pending or self.pending[0]!=digest or self.pending[1]<time.monotonic():
                raise ValueError()
            self.pending=None
            safety=self.backup(password,"safety")
            with closing(sqlite3.connect(":memory:")) as old:
                live.backup(old)
                try:
                    snap.execute("UPDATE read_clock SET seq=?", (live.execute("SELECT seq FROM read_clock").fetchone()[0]+1,))
                    snap.commit()
                    snap.backup(live)
                    check(live)
                    if identity(live)!=identity(old) or live.execute("SELECT count(*) FROM activities").fetchone()[0]!=count:
                        raise ValueError()
                except BaseException:
                    old.backup(live)
                    raise
            return dict(safety=safety)

    def clean(self,names):
        allowed={i["name"] for i in self.history()["items"] if i["expired"]}
        if not names or not set(names)<=allowed:
            raise ValueError()
        for name in set(names):
            (self.folder(self.options())/name).unlink()


def install(app,service):
    from starlette.concurrency import run_in_threadpool
    app.state.sync.protection=service

    @app.get("/api/v1/protection")
    def status():
        return service.history()

    @app.post("/api/v1/protection/{action}")
    async def operation(action:str,request:Request):
        if int(request.headers.get("content-length", "0"))>16384:
            raise HTTPException(413)
        body=await request.json()
        def execute():
            with service.lock:
                if action=="configure":
                    service.configure(body)
                elif action=="backup":
                    return {"name":service.backup(body["password"])}
                elif action=="verify" or (action=="restore" and body.get("confirm") is True):
                    result=service.inspect(body["name"],body["password"],action=="restore")
                    if action=="restore":
                        app.state.gateway.ledger=type(app.state.gateway.ledger)(app.state.sync.store)
                    return result
                elif action=="cleanup" and body.get("confirm") is True:
                    service.clean(body["names"])
                else:
                    raise ValueError()
                return {"ok":True}
        try:
            return await run_in_threadpool(execute)
        except Exception:
            raise HTTPException(400,"protection_failed") from None
