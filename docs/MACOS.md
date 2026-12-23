# macOS handoff · Intel and Apple Silicon

Install native Python 3.11 with SQLite 3.38+ and serialize/deserialize support, Git, Node 24.21.0 and npm 11.19.0. Check uname -m, python3.11 -V, node -p process.arch and npm -v. Use one architecture throughout. Do not copy a Windows virtual environment, native wheels or node_modules. Avoid cloud-synced folders.

```sh
git clone --branch feature/CB-001-004D-GIT-continuity https://github.com/ray-tq/cobodi.git
cd cobodi
git status -sb
cat AGENTS.md ENGINEERING_HANDOFF.md docs/PROJECT_STATUS.md
python3.11 scripts/dev.py setup
python3.11 scripts/dev.py test
python3.11 scripts/dev.py demo
```

Visit http://127.0.0.1:8766/training/?preview=1 using synthetic data. Stop with Ctrl+C. For a persistent local profile run `python3.11 scripts/dev.py start`. Test `curl -fsS http://127.0.0.1:8765/api/v1/health` from another shell. Expect schema 7 and live_ai false. One server serves the Next export and API. Migrations initialize the profile automatically. Rebuild with npm --prefix web run build after UI changes. To run browser tests install the pinned JS browser with npm --prefix web exec -- playwright install chromium then .venv/bin/python -B -m scripts.smoke. No browser is required for the setup sanity check.

## Compatibility audit

Windows uses LOCALAPPDATA/CoachBODI. macOS uses ~/Library/Application Support/CoachBODI with LOCALAPPDATA unset. Linux uses XDG data storage for offline CI. pathlib, subprocess, atomic replacement, SQLite transactions and in-process locks replace shell and OS-specific startup assumptions. Single process only. The lockfile lists Darwin SWC binaries. Native dependencies include SQLite, cryptography, cffi and pydantic-core. CI tests the architecture GitHub provides. Intel and Apple Silicon hardware must be checked separately.

DPAPI remains Windows-only. On macOS keyring.backends.macOS stores a device-local wrapping key in the login Keychain. The local vault contains authenticated ciphertext. The app fails closed if secure storage is unavailable. Do not copy Windows DPAPI, client files or auto-backup configuration. Linux has no live vault. Keychain use requires a trusted user session and may prompt. Provider access needs independent client setup and new browser consent. Do not register or request scopes automatically. See [setup](SETUP.md). Retest on an actual Mac before relying on live auth or automatic backups.

## Portable encrypted transfer

Follow [backup](BACKUP.md), verify the encrypted file, then use a private encrypted drive or authenticated direct transfer outside Git. Preserve the exact name and compare SHA-256 via Get-FileHash and shasum -a 256. Share no recovery password in chat. On the destination use

```sh
.venv/bin/python -B -m scripts.portable home-review --restore "/private/path/original-name.cobak"
```

On Windows substitute .venv\\Scripts\\python.exe. Enter the password at the hidden prompt and check the metadata before typing RESTORE. This creates a new local SQLite archive in the profile's archives directory, preserving original ownership and connection IDs. The extracted DB is plaintext, so use FileVault or BitLocker. The archive server runs only on http://127.0.0.1:8767/training/?preview=1 with provider transport closed, background workers disabled and write requests denied. Reopen using the same label without --restore. Stop with Ctrl+C. No overwrites, automatic merges, credential transfers or continuous sync. Keep the source intact. Restore into an existing live profile remains restricted to matching ownership.