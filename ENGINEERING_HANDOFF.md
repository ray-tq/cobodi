# CB-001-004D-GIT · Closure & COROS macOS Activation Review

Updated 2026-12-24 03:49 UTC · Repository closed · Independent Mac activation verified · Await Architect Review

## Approved baseline

[PR #1](https://github.com/ray-tq/cobodi/pull/1) merged into protected develop at [212710fbf8c2e408ac0d4951a476bd17788d4ba3](https://github.com/ray-tq/cobodi/commit/212710fbf8c2e408ac0d4951a476bd17788d4ba3). Reviewed head 1cae6b5 matched the approval exactly. [All three checks](https://github.com/ray-tq/cobodi/actions/runs/51359471514) passed including required validation. Merge tree identical to reviewed head. Local develop matched remote, protection verified, main unchanged. [Post-merge CI](https://github.com/ray-tq/cobodi/actions/runs/51363403840).

Implementation 23f4de5 retains SQLite v7, loopback, Free Mode, read-only provider controls and approved R02. Closure branch `feature/CB-001-004D-GIT-closure` updates this handoff, project status, decisions, limitations and the reviewed manifest only. No migration. See [decisions](docs/DECISION_LOG.md) for PO-GIT-01, PO-COROS-01, PO-DATA-01 and PO-LICENSE-01. License deferred.

## Independent OAuth client activation · [PR #2](https://github.com/ray-tq/cobodi/pull/2)

The owner superseded the unavailable reuse path with a single independent public client approval. Registration succeeded once. Do not register again. The historical registration helper quarantined the response. Separate validation used public discovery and the runtime existing_client contract, including its default code response type and exact previously approved authorization scope. The client was activated locally. Original loopback callback, state and S256 retained.

Live checks passed for browser consent, provider-reported scopes, verified MCP access, Keychain-backed restart persistence and matching active local connection. Automatic reconciliation stored recent COROS records and summaries. A manual recent read after restart completed without duplicate insertion. Detail and lap reads persisted with partial coverage. No history backfill, provider writes, Windows transfer or revocation. Auto Sync enabled while running. Windows operation remains unverified.

Local Chromium checks passed for overview, feed, detail, R02 calendar, sync center, connection and sync controls. No live screenshots published. Only aggregate pass/fail findings belong here. No new application code, migrations or change to the tool allowlist.

Next: Architect Review of [limitations](docs/KNOWN_LIMITATIONS.md) and the documentation PR. Keep 004E, RV-097/RV-107 E2E, full brand rollout and [future requirements](docs/PRD.md) deferred.

## Acceptance and evidence

|Source|Result and scope|
|---|---|
|Reported by Windows handoff|128 baseline tests plus three portability tests passed (131 total), production build passed. No local Windows rerun on Mac.|
|Tested on macOS 26.6.2 ARM64|131/131 offline tests passed in 68.305 s with local socket binding allowed. Setup, pip check, production export, TypeScript and platform smoke passed. Native Python 3.11.18, SQLite 3.55.0 with serialize/deserialize, Node 24.21.0 and npm 11.19.0 used a session-local PATH. See [Mac setup](docs/MACOS.md).|
|Tested UI|Loopback demo 8766 returned schema 7, live AI off and 13 synthetic activities. Overview, feed, detail, calendar, R02 preview, social recap, sync center and protection rendered. Chromium passed at 320/768/1440 and exported 1080-wide PNGs at heights 1080/1350/1920. System Chrome timed out capturing a screenshot. Use lockfile Chromium with BROWSER_CHANNEL unset. Eight screenshots remain private. [Reproducible browser checks](web/activity-smoke.mjs) use additional fixture data.|
|Tested storage|A disposable login Keychain entry and temporary Vault passed encrypted write and fresh-process retrieval. Modified ciphertext and missing key failed closed. Deletion verified. No production vault access.|
|Tested recovery|Synthetic encrypted same-owner restore, rollback and restart passed. Wrong owner and tampering rejected. Separate [portable archive](tests/test_portability.py) allowed reads and denied overwrite, sync writes and OAuth callback. No credential transfer, owner restore, physical cross-host transfer or continuous sync.|
|Independently verified on GitHub|[Implementation run 51316111016](https://github.com/ray-tq/cobodi/actions/runs/51316111016) passed Windows validation and Ubuntu/macOS portability. See [PR checks](https://github.com/ray-tq/cobodi/pull/1/checks) for the current documentation head. CI uses mocks for Keychain.|

## Publication

Keep private evidence, provider data and credentials outside Git. Review staged content, normalized export and CI under [the protocol](AGENTS.md). See the closure PR for the exact documentation revision and checks.
