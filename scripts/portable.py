"""Restore to a new isolated archive only. No provider auth or background writers."""
import argparse
from contextlib import closing
from getpass import getpass
import os
from pathlib import Path
import sqlite3
import tempfile

from backend.app import Store, create_app
from backend.platform_store import profile
from backend.protection import Protection, check, identity, layout


def transfer(source,password,destination,confirm):
    if source.is_symlink() or not source.is_file() or destination.exists():
        raise ValueError()
    with tempfile.TemporaryDirectory() as tmp, closing(sqlite3.connect(":memory:")) as snap:
        root=Path(tmp)
        p=Protection(root/"template.db")
        Store(p.path)
        folder=p.folder(p.options())
        folder.mkdir(parents=True)
        (folder/source.name).write_bytes(source.read_bytes())
        item,=p.history()["items"]
        p.decode(snap,source.name,password,item)
        with closing(sqlite3.connect(p.path)) as template:
            if layout(template)!=layout(snap):
                raise ValueError()
        count=snap.execute("SELECT count(*) FROM activities").fetchone()[0]
        if not confirm(item,count):
            return False
        destination.mkdir(parents=True,mode=0o700,exist_ok=False)
        tmpdb=destination/"partial.sqlite3"
        with closing(sqlite3.connect(tmpdb)) as db:
            snap.backup(db)
            check(db)
            if identity(db)!=identity(snap):
                raise ValueError()
        os.replace(tmpdb,destination/"archive.sqlite3")
        return True


def archive_app(folder):
    from fastapi.responses import JSONResponse
    path=folder/"archive.sqlite3"
    if not path.is_file():
        raise ValueError()
    app=create_app(path)
    app.state.sync.conn.http.close()
    with closing(sqlite3.connect(path)) as db:
        keys=db.execute("SELECT owner,connection_id FROM provider_connections WHERE active=1").fetchall()
    if len(keys)>1:
        raise ValueError()
    app.state.archive_key=keys[0] if keys else None

    @app.middleware("http")
    async def readonly(request, call_next):
        route=request.url.path
        if request.method!="GET" or (route.startswith("/api/") and
            not (route.startswith("/api/v1/activity/") or route in ("/api/v1/overview","/api/v1/health"))):
            return JSONResponse({"detail":"offline archive"},status_code=403)
        return await call_next(request)
    return app


def main():
    import uvicorn
    import re
    args=argparse.ArgumentParser()
    args.add_argument("label")
    args.add_argument("--restore",type=Path)
    a=args.parse_args()
    if not re.fullmatch("[a-zA-Z0-9_-]{1,45}",a.label):
        raise SystemExit("Use a short archive label")
    folder=profile()/"archives"/a.label
    if a.restore:
        def ask(item,count):
            print(item["timestamp"],"schema",item["schema"],"activities",count)
            return input("Create a private, unencrypted local SQLite archive in a NEW folder only? Type RESTORE: ")=="RESTORE"
        if not transfer(a.restore,getpass("Recovery password: "),folder,ask):
            return
    print("Offline archive: http://127.0.0.1:8767/training/?preview=1")
    uvicorn.run(archive_app(folder),host="127.0.0.1",port=8767,lifespan="off",access_log=False)


if __name__=="__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Archive unavailable. Check password, filename, version and unused destination.") from None
