# CB-001-004D-GIT · Closure & COROS macOS Activation Review

Updated 2026-12-23 15:03 UTC · Repository closed · Mac activation blocked · Await Architect Review

## Approved baseline

[PR #1](https://github.com/ray-tq/cobodi/pull/1) merged into protected develop at [212710fbf8c2e408ac0d4951a476bd17788d4ba3](https://github.com/ray-tq/cobodi/commit/212710fbf8c2e408ac0d4951a476bd17788d4ba3). Reviewed head 1cae6b5 matched the approval exactly. [All three checks](https://github.com/ray-tq/cobodi/actions/runs/51359471514) passed including required validation. Merge tree identical to reviewed head. Local develop matched remote, protection verified, main unchanged. [Post-merge CI](https://github.com/ray-tq/cobodi/actions/runs/51363403840).

Implementation 23f4de5 retains SQLite v7, loopback, Free Mode, read-only provider controls and approved R02. Closure branch `feature/CB-001-004D-GIT-closure` updates this handoff, project status, decisions, limitations and the reviewed manifest only. No migration. See [decisions](docs/DECISION_LOG.md) for PO-GIT-01, PO-COROS-01, PO-DATA-01 and PO-LICENSE-01. License deferred.

## Activation gate

Public discovery passed the existing issuer, resource, PKCE S256 and scope checks. No approved coros-client.txt or matching coros-registration.json was available in the native profile. No new registration or token exchange. No persistent server, athlete sync or live UI validation. Coverage, freshness, ownership, deduplication, provenance, enrichment and manual/auto sync remain unmeasured. Previous demo evidence is synthetic.

1. Resume only with owner-controlled encrypted transfer of the approved public client ID and matching public registration fields. Exclude tokens, secrets, DPAPI, logs and databases. Validate existing_client, device reuse eligibility and exact original scopes before browser consent. Stop on mismatch. Registration requires separate approval.
2. Use the existing persistent app on loopback 8765 for the original callback, preserve state and S256, and let the owner sign in. Verify granted scopes, identity, local ownership and Keychain persistence after restart. Windows was untouched and its operation remains unverified.
3. After verification, run bounded recent reads, check persisted records and gaps, validate manual and auto sync and live views. Keep tool eligibility, budgets, backoff and FIT restrictions. Avoid concurrent polling and historical backfill. No writes, migration or continuous cross-host sync.

Await Architect Review. Preserve [004E findings and CI debt](docs/KNOWN_LIMITATIONS.md), including RV-097/RV-107 live E2E. No 004E or [future product work](docs/PRD.md) started.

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
