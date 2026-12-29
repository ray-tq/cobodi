# 004E · Sports Intelligence Readiness Gate

Personal Alpha only. These minima are data sufficiency checks for the stated operation, not physiological thresholds. A single observation supports display only. Two observations allow a difference, not a reliable trend. Where no approved method defines an adequate sample, keep the capability gated. The live check had limited recent coverage. The seven-tool contract establishes no provider-wide absence. Gaps below are observations or adapter limits unless explicitly stated.

|Capability and status|History and minimum rationale|Verified inputs|Gaps, calculation and validation needed|Next action|
|---|---|---|---|---|
|Basic activity analytics · READY WITH LIMITATIONS|One eligible record for a count, one known value per displayed sum|Local dates, scoped observations, run splits, activity seconds|Weighted fixtures and UI checked. History gaps, unit ambiguity outside paired road group|Show paired counts and partial labels|
|Historical trends · INSUFFICIENT DATA|At least two completely scanned equal periods per sport to compare|Window checkpoints and local week/month reducers|No complete baseline. Unsynced days cannot be treated as rest|Resolve gaps and compare source totals|
|Running assessment · INSUFFICIENT DATA|Repeated comparable runs in at least two windows to separate session variation from period change|Distance, pace and HR on supported runs|Workload, terrain, effort and representative history incomplete. No approved inference method|Validate intensity and comparability first|
|Individual intensity profile · NOT IMPLEMENTED|At least one valid dated threshold assessment per sport and subsequent independent observations for calibration|Session HR and pace|No validated threshold source, tests or zones. Averages cannot establish thresholds|Agree threshold protocol before modeling|
|Training load · PENDING VALIDATION|One session for display. Complete matched provider periods for trend and daily reconciliation|Session load label and dated EvoLab fixture|Provider estimate scale and aggregation across sports unverified|Reconcile provider daily series separately|
|Recovery · INSUFFICIENT DATA|One aligned recovery series per displayed session, repeated comparable sessions for a baseline|Offset HR samples|Post-exercise HR is not sleep or readiness. Daily adapter and gaps need validation|Confirm time origins and recovery context|
|Race performance · PENDING VALIDATION|One confirmed event with positive verified distance and elapsed duration, independent result for comparison|Manual race tag, watch interval, synthetic elapsed pace|No official-result linkage or finish-time validation|Compare a confirmed event without overwriting watch time|
|Long-run progression · INSUFFICIENT DATA|Two explicit long runs for a difference, more periods before trend inference|Manual intent, dated distance series|No labeled longitudinal benchmark|Confirm long runs and coverage|
|HR drift and aerobic decoupling · NOT IMPLEMENTED|At least two comparable steady segments with aligned HR and output samples, interval quality rules required|Lap means only for validated cases|No verified continuous in-session stream or approved pairing method|Audit sampling and gap rejection|
|Running power · INSUFFICIENT DATA|One valid watt observation for display, repeated duration-matched samples with device provenance for comparison|Explicit average W fields|Sparse observations, no device calibration or power curve|Validate units and source comparability|
|Trail intelligence · INSUFFICIENT DATA|Multiple comparable elevation and terrain profiles across periods|Trail code and gain parser|No verified route, grade series or terrain adjustment|Verify ascent and trail splits independently|
|Swimming intelligence · PENDING VALIDATION|At least one independently reconciled swim per pool or open-water variant, repeated lengths for pace comparisons|Swim code, explicit metres and time|Lap group semantics, rests, stroke and SWOLF not validated|Obtain consented pool reference and check lengths|
|Strength and Core · NOT IMPLEMENTED|One labeled set with movement, load or hold and repetitions, repeated comparable movements for progression|Distinct taxonomy and elapsed observations|No exercise-level adapter. Time alone cannot imply load|Define per-exercise contract|
|Goal feasibility and adaptation · NOT IMPLEMENTED|A confirmed goal and constraints, representative baseline, feedback cycle and validated prerequisites above|User intent history and limited summaries|No feasibility, safety validation or planning engine. No approved sample threshold|Separate architecture and owner approval|

## Athlete Assessment input contract · v1.0 · specification only

A local snapshot requires contract version, opaque subject, connection generation, sport, IANA zone, as-of instant, inclusive requested dates, scanned windows, gaps, eligible and excluded counts and consent state. Scope every input by subject and authorized connection. No multi-user login or cloud transport is implied.

Every datum carries a typed value or null, canonical unit, semantic name, time basis, observation interval, recorded and retrieved instants, effective and expiry dates when known, provenance (provider operation, revision, source field, parser version or user event), kind (observed, estimated, target, user-reported, derived or missing), quality state, freshness and applicable denominator. Derived values require a formula version and parent references. Unknown freshness stays unknown. Use only evidence available at the cutoff. Preserve conflicting observations separately and block inference on ambiguous units, identity, incomplete prerequisites or stale data without a validated freshness rule.

|Input family|Required separation|
|---|---|
|History and personal records|Eligible activity revisions and provider PR dates with sport, verified units, completeness, workout edits and duplicates|
|Race evidence|Actual result and evidence source, watch elapsed interval and provider prediction in separate fields. A target is never a result|
|Fitness and intensity|Provider fitness estimates, threshold pace and threshold HR by sport, dated test and method|
|Load, recovery and body|Session vs daily estimates, HR sample timing, sleep, soreness, recovery observations, optional body measurements with explicit source and units|
|Goals and availability|Fixed deadline or open horizon, preferred sport, target, weekly availability, time slots, equipment and constraints|
|Feedback and safety|User report date, effort, adherence context, explicit restrictions, uncertainty, exclusions and stop conditions. Missing feedback is not evidence of safety|

Future scope preserves detailed workout prescription, proactive evidence discovery and constraint-aware planning. Skill-first, Free-first, optional multi-provider BYOK AI, COROS-first with manual imports, future isolation by user. No automated prescriptions or Phase 2 execution.

## 004F review scope
Retain all fourteen classifications and the v1.0 contract until evidence supports an explicit revision.

### 004F reassessment

Read together with the input, minimum history and dependencies in each matrix row above. The current bounded sample covers road, trail and swim. No new verified window since baseline. All current detail and lap layers remain partial by adapter design. Some individual fields are usable. No capability upgrade or approval for inference.

|Capability|Coverage and field quality|Implementation and verification|Retain|
|---|---|---|---|
|Basic activity analytics|Observed distance and workout clocks, missing movement|Paired reducers and card fixtures tested|READY WITH LIMITATIONS|
|Historical trends|No two complete equivalent intervals|Calendar observed only, period fixture|INSUFFICIENT DATA|
|Running assessment|Road reference, no comparable workload baseline|Summary comparison only, no model|INSUFFICIENT DATA|
|Individual intensity profile|No validated threshold series|No model or calibration|NOT IMPLEMENTED|
|Training load|Session estimates, no verified complete daily series|Source display tested, no interpretation validation|PENDING VALIDATION|
|Recovery|Discrete samples only, no longitudinal sleep or readiness|Sample rendering tested, no recovery score|INSUFFICIENT DATA|
|Race performance|No verified result reference|Watch basis and missing context tests only|PENDING VALIDATION|
|Long-run progression|Insufficient tagged comparable sessions|Explicit tags and reducer fixture only|INSUFFICIENT DATA|
|HR drift and aerobic decoupling|No synchronized HR and output streams|No algorithm or validation|NOT IMPLEMENTED|
|Running power|Observed session power, no calibrated history|Field coverage only, no trend validation|INSUFFICIENT DATA|
|Trail intelligence|Sparse terrain and gain data|Trail card checked, no terrain inference|INSUFFICIENT DATA|
|Swimming intelligence|Distance and duration, unresolved lap units and SWOLF|Swim layouts checked, stroke metrics unverified|PENDING VALIDATION|
|Strength and Core|No verified sets or weight mapping|Synthetic empty states only|NOT IMPLEMENTED|
|Goal feasibility and adaptation|No verified constraints or period baseline|No prescription or assessment engine|NOT IMPLEMENTED|

## 004F R03 · [review boundary](004F_R03.md)

All capability ratings above carry forward unchanged. The relative target index is display arithmetic only. No verified new health, race prediction, readiness, adherence or adaptive coaching capability. Deployment remains documentation only.

## 004G

No capability changes. Cloud hosting cannot qualify missing inputs or enable gated intelligence. Retain Basic Activity Analytics with limitations and all other existing classifications.

## 004H · Phase 2 Sports Intelligence readiness handoff

The 14-row matrix above remains the input contract. No new athlete evidence was collected. Synthetic UI, restart and CI tests establish engineering behavior only. All prior classifications carry forward. Phase 2 has not started.

|Capability|Status|Engineering evidence and first eligible action after approval|
|---|---|---|
|Basic activity analytics|READY WITH LIMITATIONS|Scoped counts and paired distance/time reducers tested. Start with provenance, completeness and missing-value indicators for known fields. Do not generalize narrow road lap validation.|
|Historical trends|INSUFFICIENT DATA|Window counters exist. Reconcile equal complete sport periods before comparing dates.|
|Running assessment|INSUFFICIENT DATA|Pace and HR available for some runs. Require matched effort, terrain and sufficient history before choosing an assessment.|
|Individual intensity profile|NOT IMPLEMENTED|Session averages do not provide thresholds. Select a dated assessment protocol and validate against independent observations.|
|Training load|PENDING VALIDATION|Dated load display exists. Reconcile provider scale and daily totals before aggregation.|
|Recovery|INSUFFICIENT DATA|Limited offset samples are not daily readiness. Resolve time origins and verify sleep and recovery inputs.|
|Race performance|PENDING VALIDATION|Watch times and intent labels need an independently matched event and elapsed result. No forecasting.|
|Long-run progression|INSUFFICIENT DATA|Require confirmed labels and repeated comparable distances with known coverage.|
|HR drift and aerobic decoupling|NOT IMPLEMENTED|Lap means alone cannot support continuous pairing. Research sampling, steady intervals and gap rejection.|
|Running power|INSUFFICIENT DATA|Sparse watt fields require device provenance, unit validation and matched durations.|
|Trail intelligence|INSUFFICIENT DATA|Sport codes and gain parsing exist. Validate grade, elevation and comparable terrain histories.|
|Swimming intelligence|PENDING VALIDATION|Separate lengths, rest and elapsed semantics against independent pool or open-water references.|
|Strength and Core|NOT IMPLEMENTED|Taxonomy alone lacks movement and load. Define set, repetition, hold and load inputs before inference.|
|Goal feasibility and adaptation|NOT IMPLEMENTED|Target arithmetic is illustrative. Require validated inputs, safety methodology, real constraints, feedback and separate approval.|

Recommended sequence after closure and explicit authorization: (1) bounded Basic Activity Analytics and quality reporting, (2) semantic validation of load, race and swimming, (3) history-based comparison only on verified coverage, (4) research and input contracts for unsupported capabilities. Missing inputs block dependent work. No blanket authorization for algorithms or new provider access.

## CB-002-000 · executable ceilings

[Gate](../foundation/analytics.py) preserves the exact 14 rows above. Regression checks row names and classifications as well as rejection paths. Counts remain 1 limited, 3 pending validation, 6 insufficient, 4 unimplemented. Only basic activity analytics may yield bounded observations. Unsupported sport or blocked quality applies to the request. No unrestricted Ready outcome is authorized. [Arithmetic checks](INTELLIGENCE.md) do not resolve independent source validation, long-run coverage, stream alignment, unknown power units, threshold calibration or exercise details.

## CB-002-001 V1 · Running-first

Basic activity analytics stays READY WITH LIMITATIONS. All 14 ceilings unchanged. Road elapsed pace is bounded arithmetic within that capability. See ROADMAP for independent sport and hybrid gates.
