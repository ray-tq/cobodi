"""Inspect index blobs only. Never emit matched content."""
import re, subprocess
from pathlib import PurePosixPath

def git(*args):
    return subprocess.check_output(["git",*args])

bad=[]
files=git("ls-files","-z").decode().strip("\0").split("\0")
for name in files:
    p=PurePosixPath(name)
    data=git("show",":"+name)
    if (p.suffix.lower() not in {".md",".py",".sql",".sha256",".css",".ts",".tsx",".js",".mjs",".json",".svg",".yml"}
        and name not in {".gitignore",".gitattributes","requirements.txt",".env.example"}):
        bad.append(name)
    if (len(data)>1024*1024 or b"\0" in data or data.startswith(b"SQLite format") or
        set(p.parts)&{"private","exports","node_modules","backups",".next","runtime","data"} or
        re.search(r"(?i)(coros-client|registration\.json|\.sqlite|\.db\b|credential.*\.json|\.env(?!\.example))",name) or
        re.search(rb"""(?i)-----BEGIN [A-Z ]*PRIVATE KEY|github_pat_[\w]{20,}|gh[pousr]_[\w]{30,}|sk-[\w-]{24,}|Bearer [\w.-]{24,}|[?&](?:code|access_token)=[\w.-]{20,}|["'](?:access_token|refresh_token|client_secret|api_key)["']\s*:\s*["'][\w.-]{20,}|C:\\Users\\|["'](?:latitude|longitude|gpsLat|gpsLon)["']:\s*-?\d+\.\d{4,}""",data)):
        bad.append(name)
    if name.startswith(".github/workflows/") and (b"contents: read" not in data or
        re.search(rb"pull_request_target|write-all|secrets\.|self-hosted|uses: (?![\w/-]+@[0-9a-f]{40}\s)",data)):
        bad.append(name)
if bad:
    raise SystemExit("Review required: "+", ".join(sorted(set(bad))))
print("Index policy passed",len(files))
