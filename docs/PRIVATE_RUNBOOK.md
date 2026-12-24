# 004G · Private preview runbook

Design only. No live execution authorized. This release is a read-only preview with provider transport disconnected. Do not expose the local development command to a network. The preview cannot activate sync.

## Release preparation

Use native systemd with one non-root process and a fixed state path. A container would still need a protected key mount, persistent local volume, host overlay and image management. No additional isolation claim. Require patched Linux ARM64, Python 3.11 with SQLite >=3.38 and serialize support, Node 24.21.0 for build only. Ubuntu 24.04 requires a separately verified Python 3.11 build. Verify trusted interpreter provenance and wheel availability on the target architecture before deployment. Stop if unavailable.

On an isolated build machine verify the approved full SHA against PR checks. Use a fresh detached checkout, no local environment files. For a matching architecture run the following and capture dependency versions and artifact hashes for the release record.

```sh
set -eu
test "$(git rev-parse HEAD)" = "$REVIEWED_SHA"
test -z "$(git status --porcelain)"
python3.11 scripts/dev.py setup
python3.11 scripts/dev.py test
.venv/bin/python -B -m scripts.private_runtime unit "$REVIEWED_SHA" > /tmp/cobodi-preview-"$REVIEWED_SHA".service
```

Transfer only reviewed code and built web/out via approved private administration. Never transfer a workstation virtualenv, personal state, node_modules or .git. Install to /opt/cobodi/FULL_SHA. On target create a fresh .venv with Python 3.11, install locked requirements with pip install --only-binary=:all: -r requirements.txt and run pip check and python -B -m scripts.platform_smoke under the venv before setting private environment. Verify checksums. Keep release files root-owned, immutable to service account. Retain prior release. No automatic rollout.

## Separate secrets and access

Dedicated non-login user and group cobodi, no sudo. Owner-only root configuration directory /etc/cobodi. Generate once using the release interpreter under root with umask 077 and python -B -m scripts.private_runtime generate /etc/cobodi/keys. Refuses an existing folder. Three independent 32-byte files. Detach keys from state disk using a separately protected mount or approved system credential store before any private data. Escrow encrypted recovery material offline separately from backups. Root-controlled files and [systemd credentials](https://man7.org/linux/man-pages/man5/systemd.exec.5.html) must yield service-owner-only copies. Test ownership and permissions before accepting the host.

Template for /etc/cobodi/preview.env with owner-only access. Replace host and identity privately.

```ini
COBODI_MODE=private
COBODI_STATE=/var/lib/cobodi
COBODI_SYNC_OWNER=mac
COBODI_HOST=replace.replace.ts.net
COBODI_OWNER=replace@example.invalid
```

Verify generated unit with systemd-analyze verify, install as cobodi-preview.service, reload systemd and enable only after authorization. Check service status, host firewall and socket binding 127.0.0.1:8770 only. Resource controls require systemd enforcement and host firewall verification. Apply owner-only tailnet ACL first. Proposed private command on approved host is tailscale serve --bg http://127.0.0.1:8770. Require HTTPS 443, valid certificate, exact Host, Tailscale-User-Login and X-Forwarded-Proto https supplied by trusted proxy. Verify spoofed headers rejected or replaced, anonymous callers denied, alternate device denied, no public ingress and no Funnel. If proxy behavior differs, stop and review. Never loosen middleware. No direct TLS test in local synthetic smoke.

Deliver the 64-character hex representation of login through an approved offline password manager only. Never print to logs or shell history. Use /login and /logout. One in-memory session, 30 minutes absolute, replaced on login and invalidated on logout or restart. Five failed attempts impose a five-minute cooldown. Require exact HTTPS origin on form mutations. All application mutations denied. Some local UI controls therefore cannot operate. Disable overlay access and restart on suspected loss. Rotate login offline with service stopped.

Vault rotation requires verified encrypted recovery copy, stopped service, old and fresh separate key directories and a restricted temporary folder. Read using LinuxVault with the bound identity, write under the new key in staging, verify read-back equality in memory, install both parts under maintenance lock, then restart and validate. Revert both on failure. Never regenerate an absent key over existing data. Deletion unlinks current ciphertext only. Revoke compromised authorizations only with separate consent. Privileged host compromise defeats this boundary.

## Operations and recovery

- Check systemctl is-active and authenticated /api/v1/health, expected schema 7. Direct unauthenticated loopback returns 403. Verify database quick check, release SHA, free space, latest archive timestamp, queue, last success, retry count and background usage via python -B -m scripts.private_runtime status as cobodi from release directory. Status is host-only, refresh disabled. Investigate below 20% free, growing WAL, backup older than 26 hours, restarts or missing health. No request logs. Unit discards stdout and stderr. Keep system metadata local.
- Store SQLite on persistent local encrypted filesystem only. Owner directory 0700, DB 0600. One worker lock, foreign keys, [WAL](https://www.sqlite.org/wal.html), graceful stop checkpoint. Stop reads before maintenance and check busy result and integrity. Never copy live files. Disk encryption does not protect an unlocked host.
- Schedule one daily offline backup via a separate oneshot as cobodi with UMask=0077, WorkingDirectory pointing at the reviewed release and LoadCredential=archive:/etc/cobodi/keys/archive. Execute .venv/bin/python -B -m scripts.private_runtime backup via absolute path. Check exit status and verified inspection before pruning. Uses [SQLite online backup](https://www.sqlite.org/backup.html), schema and version checks, scrypt and AES-GCM. Keep seven daily and four weekly points via Protection.history and clean only expired daily items after verification. Review safety and manual copies separately. No timer installed yet. Independent encrypted removable copy requires owner approval. Same-host snapshots alone cannot recover host loss.
- Restore drill in private isolated state with matching owner marker, provider identity and schema using Protection.inspect(name,password) followed within five minutes by inspect(name,password,True). Require verified connection identity and reconcile full ledger against latest accounting before any cutover. Empty replacement without matching identity stays blocked. Confirm integrity, foreign keys, activity count, revision deduplication, checkpoints and budget before release. No stale backup activation. Synthetic exercise in tests/test_private.py and migration/rollback cases in tests/test_protection.py.
- Upgrade only after verified backup and tested restore. Stop unit, preserve state and prior credentials, stage a separately reviewed SHA, validate offline and switch unit, reload then start. Private startup rejects any existing non-v7 database. Rehearse legacy conversion only on isolated copies. Failed health or ACL validation requires disabling Serve, stopping service and restoring prior unit plus compatible state and key set. No blind downgrade. Keep cloud fenced, reconcile accounting and confirm single ownership per [decision package](CLOUD.md) before local resumption.
