# 004E metric contract · v1

Source key = local owner, active connection, activity, revision, request. Provider observations retain typed values and units in SQLite v7. Derived fields are read projections. Raw numeric lap columns and selected extension metadata stay local. Full payloads are not a public artifact. Historical rows missing source fields need re-enrichment. Never infer units from magnitude. Missing renders —, never zero. Reject non-finite, negative and invalid clock components. Keep full numeric precision until display, round distance to 0.01 km, clocks to seconds or lap centiseconds, average pace to a second. No time reconstruction from pace.

|Operation and structure|Provider field and raw unit|Canonical interpretation and applicability|Evidence and limits|
|---|---|---|---|
|querySportRecords sync numbered text|labelId, sportType, startTimestamp, endTimestamp decimal strings, provider date|Separate identity and sport. UTC epoch seconds, end minus start = recorded interval, IANA date for display|No assumption of official result or continuous motion|
|querySportRecords, queryActivitySummary sync, queryActivityDetail enrich text lines|Distance km or m, Duration H:MM:SS, Average Pace M:SS /km, speed km/h or m/s|km ×1000, clock components ×3600/60/1, running pace s/km, cycling speed ÷3.6 or identity|Synthetic fixtures. Reject bare or ambiguous units and pace without running context|
|Summary and detail text|Workout Time, Moving Time H:MM:SS, Activity Duration fallback|Independent seconds. Road Summary Workout Time M:SS accepted for validated short variant. Keep Total Time distinct, no moving substitution|Road sample compared with paired laps. Provider workout clock is labelled explicitly. Total Time semantics pending|
|Summary and detail text|Average HR bpm, power W, cadence spm, elevation gain m or gain / loss m|Identity, cadence on runs, first gain only. Recovery seconds and bpm in detail are post-exercise|Synthetic and scoped live. No sensor stream interpolation|
|Road Summary text|Moving Average Pace and Adjusted Pace M:SS /km, Calories kcal, Training Load points, Aerobic TE and Anaerobic TE numeric strings|Separate provider metrics, pace s/km, kcal and unitless provider numbers. Load and effects are estimates|Live labels, no threshold bands or equivalence to effort pace asserted|
|queryActivityLapData enrich JSON lapGroups[].laps|lapIndex, time, distance, avgPace, avgHr, totalLength, mode, group type. Numeric or decimal string|Explicit cm/m/km and ms/s factors 0.01/1/1000 and 0.001/1. Road 100 paired group 2 and -1 only: cm, seconds, s/km, bpm when cumulative time, summary and single total agree. Verify pace against row distance and time. Split ordinal kept|Private reference and synthetic test_contract. A negative group code alone proves nothing. Explicit step labels only. Numeric modes await independent confirmation. Unverified legacy rows not used in analytics|
|queryEvoLab scheduled text|Dated Short-Term Load, Long-Term Load, Load Ratio, daily training load decimals|Provider estimates, preserve source numbers and day. Ratio dimensionless|Synthetic only. No derivation of per-session load|
|queryPersonalRecords scheduled text|Running timed distance km, m, mi and clock string|×1000, ×1, ×1609.344, named half/full marathon in metres and clock seconds|Synthetic only, exclude undated achievement claims|
|queryHeartRateTimeSeries on demand|Dated local minute slots or epoch seconds, bpm or missing marker|Preserve offsets. Explicit bpm samples, daily slots with uncertain unit remain unverified|Synthetic only. No automatic polling or gap fill|

## Applicability

Registry codes 100 road, 102 trail, 300 swim, 402 strength. Keep other codes unmapped. Walking, hiking and trekking are separate imports. Core shares the strength glyph. Recovery and sleep are excluded from activity totals. Race is an overlay. Keep 13 presentation groups.

|Sport|Applicable evidence beyond time and HR|Unresolved adapters|
|---|---|---|
|Road and trail|distance, pace, gain, cadence, power, adjusted pace|Continuous effort series|
|Walk, hike, trek|distance, gain, moving time|Unmapped provider variants|
|Swim|distance, explicit laps, SWOLF when verified|Stroke and provider pace per 100 m|
|Cycle|distance, speed, power, gain|Cycle cadence|
|Strength and core|sets, reps, weight if supported|Exercise mapping|
|Other|Only explicit common observations|Unknown applicability|

GET /api/v1/activity/quality filters inclusive local start, end and sport. Count verified, unit_unverified, missing, not_applicable, not_enriched, partial, parser_rejected, adapter_unsupported, provider_unsupported only with provider evidence, unknown_applicability. Partial is also a layer status. Exclude candidates and non-applicable or unknown fields from coverage denominators. Current ledger preserves request evidence, not complete historical response text.

## 004F
Effort pace is a separate analytical input. Presence of Adjusted Pace yields semantics_unverified for effort while preserving the source label. No effort equivalence inferred. Mixed validated and unresolved lap times yield partial. Unknown sport codes are counted by the local coverage endpoint. See test_contract and test_revision2. Reference comparison from 004E remains bounded to the paired road sample. No fresh multi-sport application reference was available.

## CB-002-001 V1 · Running-first

47 definitions including elapsed_pace. Road only, s/km. Divide 1000 times the sum of verified positive end minus start seconds by summed verified positive canonical metres over identical current revisions. Includes stops. No generic duration, workout time or moving time fallback. Zero metres and zero seconds remain valid component totals. No eligible pace means null with reasons.
