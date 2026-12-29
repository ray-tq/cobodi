# COBODI

Local-first athlete intelligence and adaptive coaching platform for multi-sport training. Alpha baseline v0.1.0-alpha.1. **CB-002-001 V1 · Local-first Personal Alpha · Review pending.** This is a development build. COBODI is not a medical diagnosis system.

Review local FIT/CSV imports, connect an independently authorized COROS account, inspect typed metrics and gaps, manage sync and encrypted backups, and preview calendars and shareable PNGs. Aqua Splash, Manrope, Light Mode and 13 activity icon groups are approved. R02 is the default. Use /training/?preview=1 for the reference view and /training/?preview=0 for the compact layout. See [current handoff](ENGINEERING_HANDOFF.md). Sports Intelligence, adaptive coaching and forecasting are future work.

Next.js, TypeScript and Tailwind build static pages served by FastAPI with local SQLite. Free Mode requires no key. No live AI, paid services, public server or automatic registration. You control your local data. Keep database files, logs, exports and backups private. COROS is a third-party service with its own terms. No endorsement or partnership is implied.

## Windows quick start

Use Python 3.11, Node 24.21.0, npm 11.19.0 and Edge. From the repository root in PowerShell run

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
npm.cmd --prefix web ci --ignore-scripts --no-audit --no-fund
npm.cmd --prefix web run build
& $py -B -m scripts.demo
```

Open http://127.0.0.1:8766 for an ephemeral synthetic demo. Stop with Ctrl+C. For a persistent profile use one process only.

```powershell
& $py -B -m uvicorn backend.app:create_app --factory --host 127.0.0.1 --port 8765 --no-access-log
```

Open http://127.0.0.1:8765/settings/ for account and backup controls. COROS requires a separately approved client and browser consent. See [setup and tests](docs/SETUP.md), [backup recovery](docs/BACKUP.md), [architecture](docs/ARCHITECTURE.md), [known limitations](docs/KNOWN_LIMITATIONS.md) and [status](docs/PROJECT_STATUS.md).

```powershell
& $py -B verify.py
& $py -B -m unittest discover -s tests -v
& $py -B -m scripts.smoke
```

## Distribution

Software license pending. No open-source license has been granted. External contributions are on hold. See [workflow](CONTRIBUTING.md) and [security](SECURITY.md). Manrope is obtained via Fontsource under OFL-1.1 and Lucide via lucide-react under ISC with upstream icon notices. Retain upstream package licenses when distributing builds. No provider artwork or bundled fonts in this repository.

## Cross-platform development

Read [engineering handoff](ENGINEERING_HANDOFF.md) and [Mac setup and portability](docs/MACOS.md). Use python scripts/dev.py setup, test, demo or start on Windows. Use python3.11 in place of python on macOS.
