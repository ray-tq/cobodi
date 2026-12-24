"""Single-profile loopback application. No network model adapters."""
from contextlib import closing, asynccontextmanager
from threading import Thread
from .sync import install
from .readmodel import install as install_activity
from dataclasses import astuple
import os
from pathlib import Path
import sqlite3
from time import time
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, model_validator
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .coros import Connection
from .coros_routes import attach
from foundation.imports import FileAdapter, migrate
from foundation.typed import upgrade, upgrade_sync, upgrade_read, upgrade_history, upgrade_quality
from foundation.models import Gateway, Mode, Settings, Usage, TASKS

ROOT = Path(__file__).resolve().parents[1]
OWNER = "local"


class Preferences(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Mode = Mode.FREE
    enabled: bool = False
    provider: Literal["openai","anthropic","gemini","deepseek","openrouter","compatible","ollama","local-compatible"] = "ollama"
    model: str = Field(default="", max_length=80, pattern=r"^[a-zA-Z0-9_./:-]*$")
    features: set[str] = Field(default_factory=set)

    @model_validator(mode="after")
    def valid(self):
        if not self.features <= TASKS or self.model.startswith(("sk-", "AIza")):
            raise ValueError("invalid configuration")
        if self.mode == Mode.FREE and self.enabled:
            raise ValueError("free mode")
        local = self.provider in ("ollama","local-compatible")
        if self.mode != Mode.FREE and local != (self.mode == Mode.LOCAL):
            raise ValueError("wrong provider")
        return self


class Activity(BaseModel):
    sport: str
    timestamp: int
    seconds: float
    meters: float | None
    source: str


class Overview(BaseModel):
    settings: Preferences
    coros: Literal["disconnected","connected","expired","unverified","error"] = "disconnected"
    activities: list[Activity]
    usage_count: int


class Ledger(list):
    def __init__(self, store):
        self.store = store
        with closing(store.connect()) as db:
            super().__init__(Usage(*row) for row in db.execute(
                """SELECT timestamp,provider,model,feature,task_id,input_tokens,output_tokens,
                cached_tokens,estimated_micro_usd,reported_micro_usd,token_source,status,error
                FROM usage_ledger WHERE owner=? ORDER BY task_id""", (OWNER,)))

    def append(self, row: Usage):
        with closing(self.store.connect()) as db, db:
            db.execute("""INSERT INTO usage_ledger(owner,timestamp,provider,model,feature,task_id,
                input_tokens,output_tokens,cached_tokens,estimated_micro_usd,reported_micro_usd,
                token_source,status,error) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (OWNER,*astuple(row)))
        super().append(row)


class Store:
    def __init__(self, path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            migrate(db)
            if db.execute("PRAGMA user_version").fetchone()[0] == 1:
                db.executescript((ROOT/"migrations/002_app.sql").read_text(encoding="utf-8-sig"))
            upgrade(db)
            upgrade_sync(db)
            upgrade_read(db)
            upgrade_history(db)
            upgrade_quality(db)
            db.execute("INSERT OR IGNORE INTO subjects(id) VALUES(?)", (OWNER,))

    def connect(self):
        db = sqlite3.connect(self.path)
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def read(self):
        with closing(self.connect()) as db:
            row = db.execute("SELECT json_remove(config,'$.workouts') FROM preferences WHERE owner=?", (OWNER,)).fetchone()
            return Preferences.model_validate_json(row[0]) if row else Preferences()

    def runtime(self):
        p = self.read()
        return Settings(mode=p.mode, enabled=p.enabled, features=frozenset(p.features), default=p.model)


def create_app(path=None):
    mode=os.environ.get("COBODI_MODE","local")
    if mode not in ("local","private"):
        raise ValueError("deployment mode")
    access=None
    if mode=="private":
        from .private_access import prepare,offline
        import httpx
        if path is not None or os.environ.get("COBODI_SYNC_OWNER")!="mac":
            raise ValueError("private preview requires fenced sync")
        path,access,vault=prepare(Path(os.environ["COBODI_STATE"]),Path(os.environ["CREDENTIALS_DIRECTORY"]),
                                  os.environ["COBODI_HOST"],os.environ["COBODI_OWNER"])
    elif any(k in os.environ for k in ("COBODI_HOST","COBODI_OWNER","COBODI_STATE","COBODI_SYNC_OWNER")):
        raise ValueError("private settings in local mode")
    if path is None:
        from .platform_store import profile
        path = profile()/"coach.sqlite3"
    from . import protection
    guard=protection.Protection(path)
    if path.exists() and guard.config.exists():
        with closing(sqlite3.connect(path)) as previous:
            if protection.schema(previous)==6:
                guard.automatic(migration=True)
    store = Store(path)
    if access:
        path.chmod(0o600)
        with closing(store.connect()) as db:
            if db.execute("PRAGMA journal_mode=WAL").fetchone()!=("wal",):
                raise ValueError("WAL unavailable")
    @asynccontextmanager
    async def lifespan(app):
        service=app.state.sync
        if access:
            try:
                yield
            finally:
                service.conn.http.close()
                with closing(store.connect()) as db:
                    db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            return
        service.bind()
        service.stop.clear()
        thread=Thread(target=service.loop,name="coachbodi-sync",daemon=True)
        thread.start()
        try:
            yield
        finally:
            service.stop.set()
            service.wake.set()
            thread.join(20)

    app = FastAPI(docs_url=None, redoc_url=None,lifespan=lifespan)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=[access.host] if access else ["localhost","127.0.0.1"])
    gateway = Gateway(store.runtime, {}, lambda _: False)
    gateway.ledger = Ledger(store)
    app.state.gateway = gateway
    if access:
        conn=Connection(path.parent,httpx.Client(transport=httpx.MockTransport(offline)))
        conn.vault=vault
        attach(app,conn)
    else:
        attach(app, Connection(path.parent))
    install(app,store,app.state.coros)
    if access:
        app.state.sync.paused=True
    install_activity(app,store)
    protection.install(app,guard)
    active=0
    restoring=False

    @app.middleware("http")
    async def boundary(request: Request, call_next):
        if request.method not in ("GET","HEAD"):
            if request.headers.get("origin") != "http://" + request.headers.get("host","") or request.headers.get("x-coachbodi") != "1":
                return JSONResponse({"detail":"origin"}, status_code=403)
        nonlocal active,restoring
        exclusive=request.url.path=="/api/v1/protection/restore"
        if restoring or (exclusive and active):
            return JSONResponse({"detail":"busy"},status_code=409)
        active+=1
        if exclusive:
            restoring=True
        try:
            response = await call_next(request)
        finally:
            active-=1
            if exclusive:
                restoring=False
        response.headers["X-Frame-Options"] = "DENY"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/api/v1/health")
    def health():
        with closing(store.connect()) as db:
            return {"status":"ok", "schema":db.execute("PRAGMA user_version").fetchone()[0], "live_ai":False}

    @app.get("/api/v1/overview")
    def overview() -> Overview:
        with closing(store.connect()) as db:
            rows = FileAdapter(db,OWNER).history(int(time()),50)
        return Overview(coros=app.state.coros.status()["state"],settings=store.read(),usage_count=len(gateway.ledger),activities=[
            Activity(sport=r[1],timestamp=r[2],seconds=r[3],meters=r[4],source=r[6]) for r in rows])

    @app.put("/api/v1/settings")
    def update(settings: Preferences) -> Preferences:
        with closing(store.connect()) as db, db:
            db.execute("""INSERT INTO preferences(owner,config) VALUES(?,?)
                ON CONFLICT(owner) DO UPDATE SET config=CASE WHEN json_type(config,'$.workouts')='object'
                THEN json_set(excluded.config,'$.workouts',json_extract(config,'$.workouts')) ELSE excluded.config END""",
                (OWNER,settings.model_dump_json()))
        return settings

    @app.post("/api/v1/imports/{source}")
    async def ingest(source: Literal["fit","csv"], request: Request):
        raw = bytearray()
        async for chunk in request.stream():
            if len(raw)+len(chunk)>16*1024*1024:
                raise HTTPException(413,"file too large")
            raw.extend(chunk)
        try:
            with closing(store.connect()) as db:
                return {"count": FileAdapter(db,OWNER).ingest(bytes(raw),source,int(time()))}
        except sqlite3.IntegrityError:
            raise HTTPException(409,"invalid or conflicting sessions") from None
        except sqlite3.Error:
            raise HTTPException(503,"database unavailable") from None
        except Exception:
            raise HTTPException(422,"invalid activity file") from None

    if access:
        @app.middleware("http")
        async def authenticate(request: Request,call_next):
            try:
                response=await access.handle(request,call_next)
            except Exception:
                response=JSONResponse({"detail":"private service unavailable"},status_code=503)
            response.headers.update({"Cache-Control":"no-store","X-Frame-Options":"DENY",
                "Referrer-Policy":"no-referrer","X-Content-Type-Options":"nosniff",
                "Content-Security-Policy":"frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'"})
            return response

    if (ROOT/"web/out/index.html").is_file():
        app.mount("/", StaticFiles(directory=ROOT/"web/out",html=True),name="ui")
    return app
