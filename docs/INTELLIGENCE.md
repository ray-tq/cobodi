# CB-002-000 · Foundation V1

## Audit and plan

|Component|Disposition and boundary|
|---|---|
|backend/registry, quality.APPLIES, workouts.context|Extend taxonomy with versioned metrics. Reuse applicability and keep intent separate from sport. Display basis can vary by intent.|
|ingest.records, contract.flatten and running_contract, detail|Reuse explicit units, paired road checks and exclusion of totals. Do not reinterpret raw laps.|
|v7 activities + activity_revisions, history.load|Reuse current revision and owner/connection keys. Read in a transaction. No stored results or migration needed.|
|readmodel.unified and aggregate|Extend shared reducers. Conflicting inputs possible in summary/detail/list fallback and generic duration can become workout time. Restrict new analyses to list distance, elapsed clock and counts.|
|quality.state, fields and endpoint reports|Extend with per-request exclusions, freshness and separate scan evidence.|
|foundation.skills.REGISTRY and Engine|Extend code skills with typed local requests and execution trace. Existing Review pipeline remains for legacy skills.|
|docs/READINESS|Missing executable gate. Bind each row to minimum evidence and its existing ceiling.|
|web/app/target.ts and contract-smoke, test_analytics, test_typed|Reuse comparable prediction contract, weighted pace and synthetic provider fixtures. Defer prediction, profile inference and presentation changes.|

Plan and contract V1 — resolve skill → scoped local current observations → validate units, sport, date and identity → gate → shared reducer → typed result. No network, credentials, sync, policy change or new HTTP surface. Preserve source units in storage. Scanned windows describe provider retrieval only.

## Metric and data quality contracts · 1.0

[Machine inventory](../foundation/metrics.py) contains 46 definitions. backend.registry re-exports the shared sport titles, applicability and metrics. IDs retain Phase 1 field names. Scope, sport and time basis are part of meaning. Unrestricted workout intent means any intent within the listed sport. A null source means no analytical conversion. Existing display evidence can coexist with that restriction.

|Scope|Families and boundaries|
|---|---|
|Summary|Count, metres and elapsed seconds enabled. Activity/moving clocks, activity/moving/adjusted/effort pace, speed, mean/max HR, watts, cadence, gain/loss, energy, provider load and effects remain separate. Confirmed event finish requires independent evidence.|
|Lap and series|Distance, duration, pace, mean HR, SWOLF and sets are separate from continuous HR. Never sum groups into activities.|
|Daily and profile|Resting HR, HRV, sleep, recovery, VO2max, level, threshold pace/HR, personal records. No validated model.|
|Prediction, period and target|Provider current estimate, future forecast, independent load, goal distance/date/time/pace and comparison outputs. Existing comparison UI only.|

For COROS querySportRecords parser 1, revision schema 3, codes 100/102/300/402, the list parser preserves the distance unit alongside canonical metres. Strength distance is inapplicable. Raw km × 1000, m × 1, persisted SI × 1. Never infer a unit from magnitude or reconstruct lost raw text. When an unrecognized label was discarded upstream the result carries missing_or_unverified_measure. The watch interval uses exact end minus start in seconds. No fallback to moving time. Power with unknown units stays blocked. All other conversions require a separately reviewed tuple.

[Quality](../backend/quality.py) and [binding](../backend/intelligence.py) assess availability, applicable vs valid and missing counts, meaning, units, time order, ledger and parser provenance, optional persistence age, identity conflicts, sport and minimum usable samples. Zero counts as observed when measured. Missing, unsupported, inapplicable, not synchronized, failed retrieval, rejected parsing, ambiguous, stale and conflicting evidence stay distinct where observable. Failed calls with no stored row cannot be attributed to individual activities. Retrieval gaps use inclusive provider dates, potential truncation is separate. Enrichment requires all three endpoint states, including complete laps. Parsing completeness beyond stored records remains unknown. Neither gaps nor scans establish rest days. No historical ETA.

## Skill and result contracts · 1.0

Internal caller supplies an authorized active local Scope inside a transaction and a millisecond clock. For example, Engine(None, None, now).analyze("activity.meters", Analysis("road", first, last), LocalAnalytics(scope)). Synthetic harnesses explicitly set synthetic=True. No browser-supplied owner or connection. Use the [same registry](../foundation/skills.py) for activity.count, activity.meters and activity.elapsed. No gateway fallback. Dates are inclusive display-zone start dates, maximum 367 days. Runtime scans the connection, filtering to current revisions in one sport. No import joins or lap joins. A new ID for the same physical event remains an unresolved risk.

[Typed contracts](../foundation/analytics.py) carry result identity, pseudonymous subject, accepted activity/revision references, sport, method and skill versions, calculation time, units, source, origin, reasons, explanation and limits. Coverage.valid is sample count and Coverage.requested is the analysis period. Origin separates synthetic and COBODI-derived totals and reserves measured, provider-derived and user-defined outputs. Keep references local. Trace contains no provider call IDs. No inferred confidence.

The gate consumes counts of qualified observations and rejection flags. One valid observation supports bounded sums or count. Empty results return null. Quality blocks and unsupported outcomes are request-specific and preserve the capability ceiling. Consult CAPABILITIES for required evidence and [READINESS](READINESS.md) for remediation. Non-basic entries are admission checks only. They cannot execute a model or promote status.

## Method evidence ledger · reviewed 2026-12-25

Each row combines ID/version, name/use, sport population, required inputs, method, assumptions, failure modes, evidence and validation. Add a new version for semantic changes. Classify future published sports science with primary citation, population, protocol, independent benchmark and review date. Experimental methods remain gated. Engineering heuristics have no physiological validation.

|ID and class|Use, inputs and formula|Assumption, failure and status|Reference and fixture|
|---|---|---|---|
|activity.count 1.0 · arithmetic|Mapped sport, count current IDs|One ID per event, sparse scans undercount. Local reconciliation passed|[Typed fixtures](../tests/test_intelligence.py), revision 1 → 2 counts once|
|activity.meters 1.0 · arithmetic|Road, trail, swim, sum verified metres|Reject unscoped units. Road local reconciliation passed|Same fixtures, 1.25 km → 1250 m, zero retained|
|activity.elapsed 1.0 · arithmetic|Mapped sport, sum end − start|Includes stops. Reject contradictory clock. Road local reconciliation passed|Same fixtures, 3800 s even without duration|
|pace 1.0 · arithmetic|Run, 1000 × paired seconds / paired metres|Same basis only, missing pairs excluded. Synthetic only|[Cohorts](../tests/test_analytics.py), 1200 s / 3 km = 400 s/km|
|tpi and gap 1.0 · arithmetic|Running, target / current estimate × 100, estimate − target|Equal distance, elapsed basis, dated fitness only. No probability, training completion, forecast confidence or medical inference|[Browser contract](../web/contract-smoke.mjs), 14400 / 15300 → 94.1%, +900 s|
|load 1.0 · provider-defined|Session label only, provider formula unknown|No independent scale validation or aggregation|[Summary parser](../backend/contract.py), display only|
|similar 1.0 · engineering heuristic|Phase 1 import candidate check, sport and time/distance tolerances|Nearby distinct events may match. Excluded from new list-only path|[Read model](../backend/readmodel.py), unresolved candidates in cohort fixture|

Local read-only comparison used a separate SQL projection over one rolling 366-day road interval, distinct current records, direct clock subtraction and independent precise summation of explicit-unit distances. All three matched. This checks stored arithmetic only. No comparison with provider ground truth, scientific outcome, full historical coverage or other sports. No personal records published.

## Research backlog

See [checkpoint gates](COBODI_Project_Checklist.md) for approval dependencies. For 001 compare calendar periods and explicit clocks with independently reconciled source examples. For 002 establish event comparability and terrain controls. For 003 review sport-specific threshold protocols. For 004 evaluate steady-segment sampling and missingness bias. For 005 establish provider scales and recovery confounders. For 006 verify pool lengths, terrain and strength set semantics separately. For 007 require independent longitudinal safety and abstention review. Prioritize original provider definitions, peer-reviewed methods and relevant sports organizations. No external model has been selected.

## CB-002-001 V1 · Running-first

Compare independent SQL and Decimal arithmetic on identical stored rows via scripts.check_running. Accept exact count and elapsed, absolute differences at most 0.01 m and 0.1 s/km before display rounding. These are internal agreement criteria only. See tests/test_running.py and ENGINEERING_HANDOFF.md. No physiological inference.
