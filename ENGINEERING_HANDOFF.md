# CB-001-004D-GIT · Final Repository Review

Updated 2026-12-23 14:43 UTC · Addendum 01 · CONDITIONAL PASS

**Next action:** Product Owner reviews [PR #1](https://github.com/ray-tq/cobodi/pull/1) and decides whether to merge into develop. Stop here. Architect Review accepted the tested Mac scope. No merge, 004E, live authorization or data transfer has been approved.

## Current state

- Branch `feature/CB-001-004D-GIT-continuity` from `develop`. [Implementation 23f4de5](https://github.com/ray-tq/cobodi/commit/23f4de595482c3e7d19066621a00ccb1e3b2d05e) follows public baseline d2efd18 and CI setup 22d2010. The PR head identifies the documentation revision. Use [file history](https://github.com/ray-tq/cobodi/commits/feature/CB-001-004D-GIT-continuity/ENGINEERING_HANDOFF.md) for prior reports.
- Approved 004D V2 R02 design. Preserve local ownership, Free Mode, manual imports, allowlisted reads, explicit metric gaps and encrypted backups. [Future requirements](docs/PRD.md) cover fixed or open goals, constraint-aware adaptation, proactive evidence-based discovery, detailed prescriptions, Skill-first and Free-first operation, optional multi-provider BYOK AI and COROS-first integration. Implementation deferred.
- Complete: public baseline, protected main and develop, shared bootstrap and platform storage, encrypted snapshots, same-profile restore, isolated archive viewer and three-platform CI. SQLite v7 unchanged. No migration.
- In review: GitHub handoff and publication. Finalization changes only AGENTS.md, ENGINEERING_HANDOFF.md, docs/PROJECT_STATUS.md, docs/DECISION_LOG.md, docs/KNOWN_LIMITATIONS.md, docs/PRD.md and scripts/phase0.sha256.

## Acceptance and evidence

|Source|Result and scope|
|---|---|
|Reported by Windows handoff|128 baseline tests plus three portability tests passed (131 total), production build passed. No local Windows rerun on Mac.|
|Tested on macOS 26.6.2 ARM64|131/131 offline tests passed in 68.305 s with local socket binding allowed. Setup, pip check, production export, TypeScript and platform smoke passed. Native Python 3.11.18, SQLite 3.55.0 with serialize/deserialize, Node 24.21.0 and npm 11.19.0 used a session-local PATH. See [Mac setup](docs/MACOS.md).|
|Tested UI|Loopback demo 8766 returned schema 7, live AI off and 13 synthetic activities. Overview, feed, detail, calendar, R02 preview, social recap, sync center and protection rendered. Chromium passed at 320/768/1440 and exported 1080-wide PNGs at heights 1080/1350/1920. System Chrome timed out capturing a screenshot. Use lockfile Chromium with BROWSER_CHANNEL unset. Eight screenshots remain private. [Reproducible browser checks](web/activity-smoke.mjs) use additional fixture data.|
|Tested storage|A disposable login Keychain entry and temporary Vault passed encrypted write and fresh-process retrieval. Modified ciphertext and missing key failed closed. Deletion verified. No production vault access.|
|Tested recovery|Synthetic encrypted same-owner restore, rollback and restart passed. Wrong owner and tampering rejected. Separate [portable archive](tests/test_portability.py) allowed reads and denied overwrite, sync writes and OAuth callback. No credential transfer, owner restore, physical cross-host transfer or continuous sync.|
|Independently verified on GitHub|[Implementation run 51316111016](https://github.com/ray-tq/cobodi/actions/runs/51316111016) passed Windows validation and Ubuntu/macOS portability. See [PR checks](https://github.com/ray-tq/cobodi/pull/1/checks) for the current documentation head. CI uses mocks for Keychain.|

## Publication and pending decisions

The baseline passed public source review. Finalization publishes only reviewed text and normalized manifest hashes. The staged policy scan and export tests gate publication. Windows CI additionally scans Git history. Logs, screenshots, secrets and databases stay outside Git. [Protocol](AGENTS.md) and [decisions](docs/DECISION_LOG.md) govern future handoffs.

Keep Windows authorization intact. Separate owner decisions remain for licensing, private transfer location and any new client registration or browser consent. Intel hardware and unattended Mac backups remain unverified. [Open findings](docs/KNOWN_LIMITATIONS.md) include history gaps, duration units, sparse HR/power, sport codes and lap parsing. Direct Push stays blocked. Retain live E2E for RV-097 handshake cost and RV-107 session reuse in separately approved 004E. Brand rollout, Sports Intelligence and adaptive planning have not started.
