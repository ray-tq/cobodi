"""Run against a temporary local database, never the athlete's data."""
import os
from pathlib import Path
import socket
import subprocess
import tempfile
from threading import Thread
from time import sleep
import uvicorn
from backend.app import create_app, ROOT


def main():
    if not (ROOT/"web/out/index.html").exists():
        raise SystemExit("Run npm run build in web first")
    with tempfile.TemporaryDirectory() as tmp, socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        env = dict(os.environ, SMOKE_URL=f"http://127.0.0.1:{sock.getsockname()[1]}")
        app=create_app(Path(tmp)/"smoke.db")
        server = uvicorn.Server(uvicorn.Config(app,log_level="error"))
        thread = Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                sleep(.05)
            if not server.started:
                raise RuntimeError("smoke server unavailable")
            subprocess.run(["node","contract-smoke.mjs"],cwd=ROOT/"web",env=env,check=True,timeout=90)
            subprocess.run(["node","smoke.mjs"],cwd=ROOT/"web",env=env,check=True,timeout=150)
            from scripts.activity_fixture import seed, timing
            seed(app)
            subprocess.run(["node","activity-smoke.mjs"],cwd=ROOT/"web",env=env,check=True,timeout=150)
            timing(app)
            subprocess.run(["node","mobile-smoke.mjs"],cwd=ROOT/"web",env=env,check=True,timeout=300)
        finally:
            server.should_exit=True
            thread.join(5)
    from scripts.mobile_smoke import run
    run()


if __name__ == "__main__":
    main()