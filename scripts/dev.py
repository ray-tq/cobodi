"""Run with Python 3.11 from either platform. Only setup installs dependencies."""
import os, platform, subprocess, sys, shutil
from pathlib import Path

root=Path(__file__).resolve().parents[1]
os.chdir(root)
os.environ.update(NEXT_TELEMETRY_DISABLED="1",PYTHONUTF8="1")
py=root/".venv"/("Scripts/python.exe" if os.name=="nt" else "bin/python")
action=sys.argv[1] if len(sys.argv)==2 else ""
def run(*cmd):
    subprocess.run(cmd,check=True)

if action=="setup":
    if sys.version_info[:2]!=(3,11):
        raise SystemExit("Use Python 3.11")
    npm=shutil.which("npm.cmd" if os.name=="nt" else "npm")
    if not npm or not shutil.which("node") or subprocess.check_output(["node","-p","process.versions.node.split('.')[0]"]).strip()!=b"24":
        raise SystemExit("Install Node 24 and npm")
    print(platform.system(),platform.machine(),platform.python_version(),flush=True)
    run("node","--version")
    run(npm,"--version")
    if not py.exists():
        run(sys.executable,"-m","venv",".venv")
    run(py,"-c","import sys,sqlite3; assert sys.version_info[:2]==(3,11) and sqlite3.sqlite_version_info>=(3,38) and hasattr(sqlite3.Connection,'serialize'); print(sqlite3.sqlite_version)")
    run(py,"-m","pip","install","-r","requirements.txt")
    run(py,"-m","pip","check")
    if sys.platform=="darwin":
        run(py,"-c","from keyring.backends.macOS import Keyring")
    run(npm,"--prefix","web","ci","--ignore-scripts","--no-audit","--no-fund")
    run(npm,"--prefix","web","run","build")
    run(py,"-B","-m","scripts.platform_smoke")
elif action=="test":
    run(py,"-B","verify.py")
    run(py,"-B","-m","unittest","discover","-s","tests","-v")
elif action=="demo":
    run(py,"-B","-m","scripts.demo")
elif action=="start":
    run(py,"-B","-m","uvicorn","backend.app:create_app","--factory","--host","127.0.0.1","--port","8765","--no-access-log")
else:
    raise SystemExit("Choose setup, test, demo or start")
