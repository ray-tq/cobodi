# CB-001-004E V2 · Personal Alpha

PR #2 merged into protected develop at 53fb9faa067b45253274eb948532a9184967571c after exact head 9679974 and [3 checks](https://github.com/ray-tq/cobodi/actions/runs/51503774909) passed. Identical tree verified. 004D-GIT closed. Main unchanged. Branch feature/CB-001-004E-v2. Use git log -1 for current SHA and [branch PR](https://github.com/ray-tq/cobodi/pulls?q=head%3Afeature%2FCB-001-004E-v2) for current checks. Do not merge or start Phase 2 without approval.

Read latest entry first. Follow AGENTS.md. Keep the persistent profile separate from demo and fixtures. SQLite v7, AI off. No new provider permissions, registration, writes or unrestricted history. Preserve existing Mac and Windows sessions.

## Stage 0 · 2026-12-24 04:07 UTC · parent 53fb9fa

Approved baseline verified and Mac runtime healthy.

Changed docs/ROADMAP.md plus status, decisions, handoff and manifest. Validation: SQLite integrity ok, schema 7, verified connection and automatic reconciliation, no migration. Decision: Start 004E from protected develop on a dedicated branch.

Remaining and next action: Audit provider units and historical evidence before projection.

## Stage 1 · 2026-12-24 04:13 UTC · parent 5d87ec6

Scoped road lap normalization, summary extensions and field quality added.

Changed backend/contract.py, backend/ingest.py, backend/quality.py, backend/readmodel.py, docs/METRICS.md, tests/test_contract.py, tests/test_revision2.py, web/app/center.tsx plus status, decisions, handoff and manifest. Validation: 29 synthetic contract, typed, revision and projection cases passed. No migration. Decision: Require paired group arithmetic and independent summary agreement. Classify unsupported import adapters separately.

Remaining and next action: Validate bounded sync and reproject private evidence. Numeric step codes and other sport units remain open.

## Stage 2 · 2026-12-24 04:15 UTC · parent 7d1d9c3

Historical batches retain remaining essential enrichment and skip persisted layers on retry.

Changed backend/history.py, backend/sync.py, docs/SYNC_REVIEW.md plus status, decisions, handoff and manifest. Validation: 31 synthetic sync/history/revision tests passed. Encrypted snapshot verified before atomic local reprocessing. One bounded live window verified. SQLite v7 unchanged. Decision: Keep v7 wire priorities and per-session validation. No additional provider tools.

Remaining and next action: Implement context-aware R02 cards, classification and details. Keep session expiry and new-event latency open.

## Stage 3 · 2026-12-24 04:21 UTC · parent 187252a

Default R02, sport cards, six detail areas, metric icons, local workout edit history and race context implemented.

Changed backend/app.py, backend/readmodel.py, backend/workouts.py, docs/BRAND_GUIDELINES.md, tests/test_workouts.py, web/app/center.tsx, web/app/experience.tsx, web/app/metrics.tsx, web/app/preview.css, web/app/preview.tsx, web/smoke.mjs plus status, decisions, handoff and manifest. Validation: Build, TypeScript, 5 app and workout tests, synthetic browser smoke including race reload and three PNG sizes, local live UI at three widths passed. Decision: Keep user annotations under owner preferences keyed by source and connection. Preserve null versus Other and never substitute moving time for race elapsed.

Remaining and next action: Validate analytics by time basis. Numeric lap modes remain neutral. No GPS or unsupported coaching.

## Stage 4 · 2026-12-24 04:23 UTC · parent 97e5852

Separate time cohorts, paired pace, long-run series and typed revision equality verified.

Changed backend/contract.py, backend/ingest.py, backend/readmodel.py, docs/ANALYTICS.md, tests/test_analytics.py, web/app/experience.tsx, web/app/metrics.tsx plus status, decisions, handoff and manifest. Validation: 26 analytics, contract, history, workout and projection tests passed. Live reference matched within documented scope. Decision: Retain revision history, reject ambiguous totals from individual display, use measured paired times for aggregate pace.

Remaining and next action: Complete readiness matrix and clean validation. Full history, step labels and adjusted versus effort semantics remain open.

## Stage 5 · 2026-12-24 04:26 UTC · parent def0179

Fourteen capability reviews, assessment input v1, findings register and budget-preserving selected priority implemented.

Changed README.md, backend/history.py, backend/sync.py, docs/ARCHITECTURE.md, docs/DECISION_LOG.md, docs/FINDINGS.md, docs/KNOWN_LIMITATIONS.md, docs/READINESS.md, docs/SYNC_REVIEW.md, foundation/typed.py, tests/test_workouts.py, web/app/experience.tsx plus status, decisions, handoff and manifest. Validation: Stage 4 clean install 137 tests passed. Priority follow-up 45 targeted cases passed. No schema migration. Decision: Limit positive readiness to scoped observed analytics and keep private evidence local.

Remaining and next action: Recheck clean regression and CI, then await Final Architect Review. See docs/READINESS.md and docs/FINDINGS.md. Do not enable Phase 2.
