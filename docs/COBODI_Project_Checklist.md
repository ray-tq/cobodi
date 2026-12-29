# COBODI — Master Project Checklist

Updated: 25/12/2026 | Checkpoint: 004H V1 Phase 1 Final Closure Review | Historical 004F commit: `0d4ba07d3d3a42732001911e4675485a9fe347d7`

**Status:** 004F V1 R03 CONDITIONAL PASS approved by Product Owner. PR #4 merged into develop. 004G accepted conditionally. Provider selection and deployment deferred by PO. See checkpoint ledger below.

Status: [x] accepted/completed within stated scope; [ ] outstanding. Evidence labels: Independent = checked in uploaded UI package; Reported = Codex report; Planned = not implemented/verified here.

## 1. Immediate closure checklist

- [x] 004E PR #3 merged into develop — Reported.
- [x] 004F R03 regression 146/146 and CI 3/3 — Reported, not independently rerun.
- [x] R03 UI ZIP: 12 PNGs and START.html; all 13 manifest entries verified — Independent.
- [x] Today health, recovery, performance, target, coach, workout and compact recent activities — Independent visual review, synthetic only.
- [x] Target demo: 24 days, 4:15 vs 4:00, +15 min, 94.1% — Independent arithmetic and visual review; not probability or actual forecast.
- [x] Missing-data Profile B — Independent visual review; no invented prediction or workout.
- [x] Historical Sync synthetic demo — Reported PASS under approved demo-only acceptance; images 09–10 show replayed API states, not live execution.
- [x] Icon consistency 13/13 — Reported test; independent visual sample only, no source/token audit.
- [x] PO-004F-05: Conditional PASS closure approved.
- [x] PO-004F-06: merge PR #4 into develop authorized.
- [x] Reviewed head matched, [3 CI checks passed](https://github.com/ray-tq/cobodi/actions/runs/51552300896), [PR #4](https://github.com/ray-tq/cobodi/pull/4) merged into develop at 41c4e4f386888b8204fa0e48ab8abe6f38014968. Identical tree verified by engineering.
- [x] PO-004F-07: start 004G authorized; provisioning, private data transfer and costs remain separately gated.

## 2. Historical 004F acceptance gates

| Gate | Status | Evidence / limitation |
|---|---|---|
| A Repository & Roadmap | PASS reported | PR #4 merged |
| B Historical Sync Mechanism | PASS demo | Synthetic acceptance only |
| C Metric Integrity & Sync | CONDITIONAL PASS | Actual history and semantics incomplete |
| D Mobile UX | CONDITIONAL PASS | Visual review passed; physical device deferred |
| E Engineering/Security/Privacy | PASS reported | No independent code/security audit in R03 |
| F Readiness documentation | PASS reported | No analytical readiness upgrade |

## 3. Findings and operational backlog

| ID | Priority | Work | Status | Next action |
|---|---|---|---|---|
| RV-094–137 | Existing | Prior data/UI/engineering findings | Carry forward existing register | Reconcile against docs/REVIEW_FINDINGS.md; do not bulk close |
| RV-138 | Cloud blocker | Linux credential vault | Implemented, POSIX tests | Deferred service key delivery and rotation validation |
| RV-139 | Cloud blocker | local-only auth/network | Private preview only | Deferred live HTTPS and perimeter validation |
| RV-140 | P0 | Detail/Lap completeness | Partial | Validate endpoint-specific completeness |
| RV-141 | P0 | Live throughput | Deferred | Observe real sync within budget |
| RV-142 | P1 | Budget fairness | Open | Validate initial/daily scheduling |
| RV-143 | P1 | Progress/ETA | Partial | Measured throughput; no unsupported ETA |
| RV-144 | P0 | Today Personal Coach | Accepted visual scope | Preserve layout; real intelligence later |
| RV-145 | P1 | Feed filters | Improved, reported | Verify in later interaction review |
| RV-146 | P1 | Detail hierarchy | Improved, reported | Verify in later interaction review |
| RV-147 | P1 | Coach naming | Proposed closure, reported | Confirm repository evidence |
| RV-148 | P1 | Advanced Diagnostics | Proposed closure, reported | Confirm repository evidence |
| RV-149 | P2 | Social Recap composition | Improved, reported | Further polish backlog |
| RV-150 | P1 | Icon registry | Proposed closure | Visual sample consistent; 13/13 tests reported |

Actual baseline (reported, counts retained in private Architect original). Summaries persisted, Detail incomplete, only narrow road lap distance/time evidence. Historical windows pending with internal rolling budget exhausted. Engineering read-only aggregate comparison matched R03 at checkpoint 0. No new COROS calls for demo. Live validation deferred, not waived for analytical readiness.

## 4. Roadmap and work checklist

| Phase | Status | Main work |
|---|---|---|
| 0 Product & Architecture | Completed | Preserve decision log and skills architecture |
| 1 004A–004E Foundation | Closed with limitations | Maintain data quality and sync backlog |
| 1 004F Mobile/Data | Conditional acceptance approved | Merged into develop |
| 1 004G Free Cloud & Security | Accepted · CONDITIONAL PASS | Engineering retained, selection and deployment deferred |
| 1 004H PWA & Real-device | Final review | Browser validation only. Physical devices, HTTPS and PWA installation deferred |
| 2 Sports Intelligence | Gated | Capability-specific validated analytics |
| 3 Knowledge & Proactive Coaching | Planned | Evidence-based skills and discovery |
| 4 Goal-based Adaptive Training | Planned | Goal feasibility, schedule, prescription, adaptation |
| 5 Nutrition, Body & Race | Planned | Nutrition, body/recovery and race strategy |
| 6 AI, Native & Cross-device | Planned | Optional BYOK, native app, device sync |
| 7 Validation & Maturity | Planned | Backtesting, reliability and product quality |

### 004G — Free Cloud Deployment & Security

Open hosting and operational items below are deferred. Only technical review is current. No automatic restart.
- [ ] Verify Oracle free-tier eligibility, availability, costs and alternatives; no guarantee of zero cost.
- [x] Design Linux credential vault; authentication, user isolation, private HTTPS and OAuth callback policy.
- [ ] Persistent storage, encrypted backups, restore/rollback, single sync owner and budget preservation.
- [ ] Obtain explicit authorization before provisioning, moving private data or credentials, or incurring costs.
- [ ] Verify COROS MCP cloud/redirect/client policy and supported authorization flow; no new registration or scope without approval.
- [x] Evaluate Oracle Always Free and alternatives with dated official evidence, resource reclamation, storage, egress, IP and backup costs; no paid fallback.
- [x] Implement and test Linux vault, private access, authentication, CSRF/session controls, user isolation and deny-by-default provider policy using synthetic data.
- [ ] Build reproducible ARM64-compatible deployment, service supervision, health checks, redacted logs and rollback.
- [x] Define migration/re-sync options and preserve rolling request ledger; prevent simultaneous Mac/cloud sync ownership.
- [ ] Obtain separate PO approval of exact provider, resources, access, migration and cost exposure before live provisioning or data transfer.
- [ ] Validate deployment, security and operation with Mac off if authorized.
- [x] 004G technical gates, commit, PR and CI recorded in H1. Operational gates remain deferred.

### 004H — revised scope under PO-004H-02
- [x] Demo manifest, browser cache and authentication checks.
- [ ] DEFERRED · phone installation, standalone lifecycle and private HTTPS.
- [ ] DEFERRED · Physical phone tests including navigation, touch, charts, safe areas, back navigation, performance.
- [ ] Today: hide technical timezone, reduce scrolling to Coach/workout; retain recent activities as secondary.

### Phase 2–4 — Intelligence and training (not started)
- [x] Reassess all 14 readiness capabilities; only Basic Activity Analytics currently ready with limitations (reported).
- [ ] Verify historical coverage, sport mapping, metric semantics and required analytical inputs.
- [ ] Athlete Assessment, intensity profiles, trends, validated current fitness and race forecasting.
- [ ] Knowledge modules, evidence evaluation, proactive intervention discovery.
- [ ] Fixed-date and open-ended goals; feasibility, availability constraints, periodization, precise workout prescriptions, plan vs actual and safe adaptation.
- [ ] No unvalidated success probabilities, readiness scores or training recommendations.

### Phase 5–7 (not started)
- [ ] Nutrition, body and recovery, race strategy.
- [ ] Optional AI with explicit permissions and cost controls; native framework decision and cross-device architecture.
- [ ] Historical backtesting, independent regression, reliability and maturity gates.

## 5. Product constraints and handoff

Mobile-first, desktop-compatible, local-first foundation, Free-first, Skill-first, Optional AI, direct COROS only. Aqua Splash light identity; shared 13 activity icon groups. Today prioritizes Health + Performance + Target + Coach. Keep actual and synthetic data separate. No new provider scopes/tools/writes, FIT expansion, Strava/Garmin, cloud provisioning or AI calls without appropriate approval. Maintain private evidence outside public GitHub.

At every checkpoint: read AGENTS.md and ENGINEERING_HANDOFF.md; update PRD, roadmap, status, decisions, findings, limitations and readiness; record tests, commit, PR, CI, privacy audit and outstanding PO decisions. Update this checklist with evidence and dates; repository remains canonical.

## 6. Review limitations

R03 review checked all 12 screenshots visually (contact sheet and full Today A) and 13 manifest entries. No source execution, independent regression, physical-device testing, live COROS validation or repository write. Other R03 improvements not pictured remain reported, not independently confirmed. Prior finding definitions and dispositions must be reconciled with the canonical repository register. Proposed future checkpoint assignments are Architect recommendations, not new implementation approvals.

## 7. Decision update — 24/12/2026

PO-004F-05/06/07 approved explicitly. No other approval inferred. Architect recommends staged 004G feasibility, synthetic security validation, then separately approved private deployment. Oracle and private overlay networking are candidates, not selected providers. No account creation, provisioning, cost commitment, credential transfer or repository merge performed by Architect.

## 8. Historical engineering checkpoint ledger · 004G

### Checkpoint 0 · 2026-12-24 09:52 UTC · parent 41c4e4f

PO-004F-05/06/07 recorded. Merge and tree verified, local read-only aggregate baseline unchanged, integrity OK. No live calls. Next evaluate free hosting. Carry forward all data limitations.

### Checkpoint 1 · 2026-12-24 09:53 UTC · parent dd6f876

Official pricing, threat model, sizing estimates, migration options and provider constraints reviewed in docs/CLOUD.md. Zero-cost entitlement and private OAuth blocked on confirmation. Next implement isolated security tests.

### Checkpoint 2 · 2026-12-24 09:54 UTC · parent dd99ad6

Private read-only mode and Linux vault implemented. Five POSIX synthetic tests passed on Mac for authentication, expiry, cross-owner rejection, vault recovery, tampering and sync fence. Hosted Linux results tracked in PR. No real HTTPS or Linux service claim. Next validate release and backup.

### Checkpoint 3 · 2026-12-24 09:58 UTC · parent 6a9ea28

Release unit generator, operations command and verified backup prepared. Seven Mac POSIX tests passed, including loopback Uvicorn. Restore/restart also preserved a full synthetic 48-read ledger. Build, TypeScript and eight browser widths passed. See docs/PRIVATE_RUNBOOK.md. ARM64 service and off-host disaster recovery untested. Next review authorization gates.

[Deployment decision package and acceptance gates](CLOUD.md) · [Runbook](PRIVATE_RUNBOOK.md) · [PR #5 checks](https://github.com/ray-tq/cobodi/pull/5/checks). Implementation f092174. Review CI for latest head. A PASS, B BLOCKED, C/D CONDITIONAL PASS, E BLOCKED, F/G PENDING AUTHORIZATION. Checkpoint 5 not started.

### Checkpoint 4 · 2026-12-24 10:00 UTC · parent f092174

CB-001-004G V1 — Deployment Authorization Gate. Mac 153/153 including 7 POSIX security and recovery cases. Build, TypeScript and browser smoke passed. ARM64 CI added. Keep Mac as sole owner. Await explicit decisions on eligibility, provider, billing, access, OAuth and transfer. No deployment or merge.

## 9. Historical · 004G Technical Closure Review · 2026-12-24 16:46 UTC

- [x] PO approved deferral of provider selection and deployment. Neither Oracle nor Google Cloud selected.
- [x] Retain vault, authentication, backup, sync fence, runtime tools and operational documentation at implementation f092174 and CI baseline 37565d7.
- [x] Review [security findings](REVIEW_FINDINGS.md), [current gate matrix and test evidence](PROJECT_STATUS.md) and [local mobile feasibility](ROADMAP.md).
- [x] Final Architect Review, latest [CI](https://github.com/ray-tq/cobodi/pull/5/checks) and PO closure/merge decision on [PR #5](https://github.com/ray-tq/cobodi/pull/5).
- [x] Separate approval to start 004H. Phase 2 remains gated. No change to analytical readiness.

## 10. 004H V1 · Local Mobile Validation & PWA Feasibility

### H1 · 2026-12-25 · PASS

- [x] PO-004G-C01 accepted 004G Technical Closure as CONDITIONAL PASS.
- [x] PO-004G-C02 approved [PR #5](https://github.com/ray-tq/cobodi/pull/5). Head e94199d7a17a9345d4fce58f354a93b66ab1bb43 unchanged, [four CI checks green](https://github.com/ray-tq/cobodi/actions/runs/51628024846). GitHub merge commit a5ae452f247b3299d00b6f5479eb6ee0299c3e12 into develop, identical tree verified. Clean feature/CB-001-004H-v1 created at merge. Main unchanged.
- [x] PO-004G-C03 defers hosting and retains Local-first. PO-004H-01 authorizes 004H only. Phase 2 not started.
- [ ] Real-device acceptance, final Architect review and explicit PO acceptance remain separate.

### H2 · 2026-12-25 · secure preview

- [x] Disposable synthetic web preview, fixture-only vault, closed provider transport and inactive worker. Host, peer, Origin, plaintext rejection, session, CSRF, logout and read-only API tested. Local TLS handshake verified with explicit trust and non-allowlisted Mac rejected.
- [x] Chromium touch emulation on loopback exercised Today A/B, five tabs, detail, chart, calendar, export and recovery.
- [ ] Verify physical phone and installation separately. Desktop certificate warning is not iPhone evidence.

### H3 · 2026-12-25 · revised authorization

- [x] PO-004H-02 approved. Physical access, HTTPS, phone UX, PWA installation and cloud deployment DEFERRED. Local-first Mac retained.
- [x] Architect accepted the reported local certificate checks only. [Cleanup](CLEANUP_004H.md) verified. No session renewal. RV-154 remains open for any future preview.
- [x] Preserve isolated browser regression, synthetic fixtures and [PWA feasibility evidence](PWA_FEASIBILITY.md). No physical or installation PASS.

### H4 · 2026-12-25 · Phase 1 Final Closure Review

- [x] [Closure report and A–F gates](PHASE_1_CLOSURE.md), [browser evidence](MOBILE_VALIDATION.md), [14-capability handoff](READINESS.md) and [remaining findings](REVIEW_FINDINGS.md).
- [ ] Architect and PO final acceptance. Keep feature PR open pending explicit merge approval.
- [ ] Phase 2 NOT STARTED. A separate decision is required for any implementation.

Engineering baseline adcb334. Mac regression 155/155, export 3/3, browser, build and TypeScript passed. Review current hosted checks in the [004H PR](https://github.com/ray-tq/cobodi/pulls?q=head%3Afeature%2FCB-001-004H-v1).

## 2026-12-25 · CB-002-000 V1 · current ledger (supersedes previous next steps)

0. PO-004H-03 approved Phase 1 CLOSED — CONDITIONAL PASS, Local-first Personal Alpha. PO-004H-04 approved [#6](https://github.com/ray-tq/cobodi/pull/6), reviewed 178f64eeab0fb17f8a450fc75aee997432e244f0 ([CI 4/4](https://github.com/ray-tq/cobodi/actions/runs/51731130366)), merged a8bd5aa2c155d6b1a9fdba16750edcd3c9b3867c into develop with identical tree. Clean synchronized develop → feature/CB-002-000-v1. Runtime schema v7, local log 155 OK. Retain all prior findings including RV-154 before any future HTTPS trial. Physical access, installation and cloud DEFERRED.
PO-002-01 approves direction for every row. PO-002-02 authorizes implementation of 000 only. PLANNED means unimplemented, untested, no acceptance evidence and blocked on separate PO authorization plus preceding review. Research requirements below are proposed gates.

|CB-002|Objective and scope|Dependency, findings and blockers|Required gate and evidence|Implementation / validation / PO|Next review|
|---|---|---|---|---|---|
|000|Sports Intelligence Foundation|004H, partial history|A–H below|IN PROGRESS / pending / start approved|000 review then 001 decision|
|001|Basic Activity Analytics|000, gaps|Reconcile sport periods with independent totals|PLANNED|002|
|002|Running Performance Assessment|001, mixed effort|Comparable runs and event references|PLANNED|003|
|003|Individual Intensity Intelligence|002, absent thresholds|Dated protocols and calibration holdout|PLANNED|004|
|004|Endurance & Fatigue Intelligence|003, missing streams|Aligned steady segments and gap tests|PLANNED|005|
|005|Training Load & Recovery Intelligence|004, scale unknown|Reconcile daily provider series and missing days|PLANNED|006|
|006|Multi-sport Intelligence|005, missing sets and laps|Sport-specific reference fixtures|PLANNED|007|
|007|Athlete Assessment Engine|001–006, no safety model|Independent longitudinal review and abstention tests|PLANNED|PO review|
1. Architecture and contracts reviewed in [INTELLIGENCE](INTELLIGENCE.md). Scope restricted to list observations with explicit semantics.
2. Metric inventory, local quality checks, typed skill and result, executable ceilings implemented. Validation pending.
3. Mac 165/165 including 10 targeted tests. Browser 8 viewports, build, TypeScript PASS. [Independent local and synthetic evidence](INTELLIGENCE.md). No readiness promotion.
4. CB-002-000 implemented, validation complete within bounded scope. REVIEW PENDING · Architect and PO acceptance outstanding. [A–H results](../ENGINEERING_HANDOFF.md) and PR checks govern review. RV-155–157 remain open. CB-002-001 requires a new decision.

## CB-002-001 V1 · Running-first

000 accepted conditionally, #7 merged. 001 implementation and synthetic reference tests ready for review. Validate CI on PR head. Real Mac comparison pending. Keep all prior findings and readiness ceilings. Sport A–F and hybrid gates follow ROADMAP. No 002 approval.
