"""Exercise the authenticated preview with a single disposable Chromium context."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from time import sleep
import os
import secrets
import socket
import subprocess
import uvicorn
from backend.app import ROOT
from scripts.mobile_preview import Demo,preview


def run():
    with TemporaryDirectory() as folder, socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        code=secrets.token_hex(12)
        access=Demo("127.0.0.1","127.0.0.1",sock.getsockname()[1],code)
        app=preview(Path(folder),access)
        server=uvicorn.Server(uvicorn.Config(app,proxy_headers=False,access_log=False,log_level="error"))
        thread=Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
        thread.start()
        try:
            for _ in range(200):
                if server.started:
                    break
                sleep(.05)
            if not server.started:
                raise RuntimeError("preview did not start")
            subprocess.run(["node","preview-smoke.mjs"],input=code.encode(),check=True,timeout=150,
                           env=dict(os.environ,PREVIEW_URL="http://"+access.host),cwd=ROOT/"web")
        finally:
            server.should_exit=True
            thread.join(10)


if __name__=="__main__":
    run()
