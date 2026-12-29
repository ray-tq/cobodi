# Analytics validation · 004E

Only current revisions for the active scope and local imports enter projections. Keep equivalent records once. Exclude unresolved candidates. Date = start instant in selected IANA zone. Monday weeks and calendar months use half-open intervals. Start date governs cross-midnight activity assignment. Periods describe stored observations. A blank day is never proof of rest.

|Metric|Computation and minimum|Missing and coverage|Validation|
|---|---|---|---|
|Activity count, frequency, distribution|Count eligible rows per sport and period. Zero rows means zero recorded. Frequency is observed sessions per period.|Ambiguous rows counted separately. No extrapolation.|test_analytics, test_readmodel|
|Active days|Distinct local dates over eligible rows, including multiple sessions on one day|Zero recorded days does not establish inactivity|Leap day and timezone fixtures|
|Distance, mileage, longest|Sum metres or max same-sport run distance from at least one value. Divide by 1000 for km.|Separate road, trail and swim. No all-sport mileage. Track contributing fields per sport.|Cohort and calendar tests|
|Long-run progression|Chronological road or trail entries explicitly marked long with positive distance. At least two to compare.|No auto-labeling or trend inference|Single-entry fixture only|
|Duration|Sum recorded workout or activity seconds. One value required. Separate missing count.|No moving or elapsed substitution. Calendar and PNG use recorded basis only.|Calendar, import and synthetic recap smoke|
|Running activity pace|1000 × sum seconds / sum metres over same-sport positive pairs, rounded once. At least one pair.|Report paired count. Context cohorts independently pool activity, moving or elapsed seconds. Never average displayed pace.|Synthetic mismatched rounded pace and missing pairs|
|Mean HR|Sum bpm × activity seconds divided by contributing seconds. Positive duration and HR required. This estimates a session-weighted mean.|Report pair count. No recovery or daily samples used.|Weighted fixtures|
|Ascent|Sum available run gain in metres, one or more values.|Partial field count. No inferred descent.|Synthetic and reference label|
|Training load|Sum available session estimates per sport, at least one. No use of dated EvoLab estimates as session load.|No normalization or cross-provider comparison. Interpretation pending.|Reference observation, null fixture|
|Comparison|Same running sport and intent. Distance within 10%, gain per metre difference at most .005 and HR difference at most 5 bpm. Two complete observations required.|Descriptive only. No causal claim.|test_weights|
|Calendar and Recap|Share the period reducer. PNG gives counts and activity minutes with partial coverage note. No GPS or activity IDs.|Unscanned, missing, ambiguous and pending remain distinct.|Three export dimensions and calendar invalidation checked|

## Private reference outcome

The paired road response matched displayed distance after rounding, the workout clock at second precision, whole-session pace, mean HR, gain, calories, load and both Training Effect numbers. Detail response had recovery samples, not continuous workout HR. Adjusted Pace matched numerically but the equivalence to Effort Pace remains unverified. The second group matched the cumulative time and distance of individual splits and is rendered once as a separate total. Step labels remain neutral without corroboration. No generalization to trail or pool distance units. Raw values and exact local benchmark results remain private.

During a parser transition equivalent integer and decimal clocks caused redundant revisions without duplicate activities. Comparing normalized v7 columns on digest mismatch prevents replay for identical observations. Existing revisions remain intact.

## CB-002-001 V1 · Running-first

Use Engine.analyze with LocalAnalytics in an active read transaction. Analysis.calendar accepts day, week (Monday) and month. Analysis accepts inclusive date bounds and optional activity_id. Group by IANA local start date, using absolute seconds for elapsed. Count distinct current IDs, never claim unique events. Same sport and identical start/end instants flag potential duplicates. Scan evidence uses provider days and cannot certify display boundaries. Coverage.excluded gives primary exclusions. References bind accepted revisions. No UI or scheduler changes.
