"""Offline unit rendering and local service tools. Never provisions a host."""
from contextlib import closing
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import time

from backend.private_access import credential,private
from backend.protection import Protection,identity


def unit(release):
    if not re.fullmatch("[0-9a-f]{40}",release):
        raise ValueError("full release SHA required")
    root="/opt/cobodi/"+release
    return f"""[Unit]
Description=COBODI private preview
After=local-fs.target
[Service]
User=cobodi
Group=cobodi
UMask=0077
WorkingDirectory={root}
EnvironmentFile=/etc/cobodi/preview.env
Environment=COBODI_RELEASE={release}
StateDirectory=cobodi
StateDirectoryMode=0700
LoadCredential=login:/etc/cobodi/keys/login
LoadCredential=vault:/etc/cobodi/keys/vault
ExecStart={root}/.venv/bin/python -B -m scripts.private_runtime serve
Restart=on-failure
RestartSec=10
TimeoutStopSec=45
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
PrivateDevices=true
RestrictSUIDSGID=true
CapabilityBoundingSet=
RestrictAddressFamilies=AF_UNIX AF_INET
IPAddressDeny=any
IPAddressAllow=localhost
LimitCORE=0
StandardOutput=null
StandardError=null
[Install]
WantedBy=multi-user.target
"""


def generate(folder):
    folder.mkdir(mode=0o700,exist_ok=False)
    for name in ("login","vault","archive"):
        with os.fdopen(os.open(folder/name,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"wb") as f:
            f.write(os.urandom(32))
            f.flush()
            os.fsync(f.fileno())


def inspect_state(folder,release):
    db=private(private(folder,True)/"personal.db")
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as con:
        def one(sql,args=()):
            return con.execute(sql,args).fetchone()[0]
        if identity(con)[0]!=[("local",)] or one("PRAGMA user_version")!=7:
            raise ValueError("unsupported profile")
        disk=shutil.disk_usage(folder)
        return dict(release=release,health=one("PRAGMA quick_check"),free_percent=100*disk.free//disk.total,
                    db_bytes=db.stat().st_size,worker="fenced",refresh="disabled",
                    last_sync=one("SELECT max(last_ok_ms) FROM sync_control"),
                    pending=one("SELECT count(*) FROM sync_jobs WHERE status IN ('queued','running')"),
                    retries=one("SELECT count(*) FROM request_ledger WHERE retry_after_ms>0"),
                    background_24h=one("""SELECT count(*) FROM request_ledger WHERE priority>0
                        AND method LIKE 'query%' AND created_ms>=?""",(int(time.time()*1000)-86400000,)),
                    ceiling=48,latest_archive=next((i["timestamp"] for i in Protection(db).history()["items"]),None))


def snapshot(folder,key):
    password=credential(key).hex()
    db=private(private(folder,True)/"personal.db")
    if key.resolve().is_relative_to(folder.resolve()):
        raise ValueError("separate backup key required")
    guard=Protection(db)
    name=guard.backup(password,"daily")
    guard.inspect(name,password)
    return name


def serve():
    if (sys.platform!="linux" or os.geteuid()==0 or os.environ.get("COBODI_MODE")!="private"
            or os.environ.get("COBODI_STATE")!="/var/lib/cobodi"
            or os.environ.get("COBODI_RELEASE")!=Path.cwd().name
            or not (Path.cwd()/"web/out/index.html").is_file()):
        raise ValueError("unsafe runtime")
    import fcntl
    import uvicorn
    from backend.app import create_app
    folder=private(Path(os.environ["COBODI_STATE"]),True)
    with (folder/"worker.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        uvicorn.run(create_app(),host="127.0.0.1",port=8770,workers=1,proxy_headers=False,
                    access_log=False,log_level="error",timeout_graceful_shutdown=30)


if __name__=="__main__":
    os.umask(0o077)
    match sys.argv[1:]:
        case ["unit",sha]:
            print(unit(sha))
        case ["generate",path]:
            generate(Path(path))
        case ["serve"]:
            serve()
        case ["status"]:
            print(json.dumps(inspect_state(Path("/var/lib/cobodi"),Path.cwd().name)))
        case ["backup"]:
            snapshot(Path("/var/lib/cobodi"),Path(os.environ["CREDENTIALS_DIRECTORY"])/"archive")
            print("verified")
        case _:
            raise SystemExit("unit SHA | generate NEW_FOLDER | serve | status | backup")
