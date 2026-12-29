# CB-001-004E V2 · Finding reconciliation and dispositions

## Provenance

RV-094 through RV-122 use Architect Clarification 01, an authoritative reconstruction for this gate. Original wording was unavailable. The previous register at 9567beb held 27 placeholders and two substantive entries. RV-097 and RV-107 agree with [the existing distinction](KNOWN_LIMITATIONS.md) between setup cost and session reuse. Their provisional Medium estimates yield to P1. No material conflict identified. Retain any stronger originals alongside this baseline and refer material differences to Architect Review before changing dispositions.

RV-123 through RV-137 retain the approved 004E V2 wording and prior engineering severity estimates. Related IDs share tests without sharing closure. Scoped pass covers only the stated check. All remaining limitations stay open. Causes are working explanations where evidence is incomplete.

## Historical evidence supplied by the Architect

|004D review|Activities|Distance|Pace|Duration|HR|Power|Suspected duplicates|Reported tests|Independent tests|
|---|---|---|---|---|---|---|---|---|---|
|Revision 01|33|29|21|9|3|2|0|115/115|101/113|
|Revision 02|45|39|30|13|5|2|0|120/120|115/118|

These field counts are historical observations with no sport adjustment. Neither review established complete history. Revision 01 rejected some HTTP-success lap structures. Revision 02 corrected fixtures, with live validation outstanding, four verified sport codes, substantial enrichment lag and three missing-fitdecode errors. Different suite sizes prevent one-to-one failure attribution.

## Current review

Implementation 9567beb passed 138/138 locally from a clean Git archive with fresh dependencies including fitdecode 0.11.0. This is an engineering rerun. Independent replication remains pending. See [metrics](METRICS.md), [sync](SYNC_REVIEW.md), [analytics](ANALYTICS.md), [readiness](READINESS.md) and [gate evidence](../ENGINEERING_HANDOFF.md). Private reference readings remain local.

|ID|Priority or severity|Finding|Required review|Evidence and cause|Implementation and validation|Disposition and limitation|Related|
|---|---|---|---|---|---|---|---|
|RV-094|P0|Essential Field Completeness|Validate distance, duration, pace, HR and power coverage.|Sparse source fields and uneven enrichment|Scoped quality counts and applicable denominators in METRICS, synthetic contract and bounded local checks|Partial. HR and power remain sparse and older windows unknown|RV-095, RV-111|
|RV-095|P0|Duration Completeness & Semantics|Validate duration availability, units and semantic definitions.|Bare durations lack clock semantics|Explicit clocks and separate bases tested in contract and road comparison|Partial. Ambiguous units excluded|RV-094, RV-111|
|RV-096|P1|Lap Parser Reliability|Resolve rejected or unsupported lap response structures.|Nested groups and numeric strings rejected|Typed parser and contract fixtures plus one live road structure|Partial. Other shapes need samples|RV-112, RV-126|
|RV-097|P1|MCP Handshake Overhead|Measure and reduce unnecessary MCP initialization overhead.|Repeated schema discovery adds cost|Measured session setup locally and verified batched tool calls in test_session_batch|Open. No fresh event latency benchmark|RV-107, RV-116|
|RV-098|P0|Historical Coverage|Distinguish retrieved date range from verified historical coverage.|Retrieval dates can span gaps|Window tracking in test_history and one bounded live scan|Partial. Only verified intervals count|RV-111, RV-113|
|RV-099|P1|Visual Consistency|Validate consistency with approved Brand Guidelines and Aqua Splash.|Two UI modes can drift|R02 default, contrast and responsive smoke passed|Pending Aqua Splash visual sign-off|—|
|RV-100|P1|Recap Data Accuracy|Ensure partial data is not presented as complete.|Incomplete periods can distort totals|Recorded durations and contributing counts checked in analytics fixtures and PNG smoke|Partial. Full-period source comparison pending|—|
|RV-101|P1|Independent Regression|Reconcile independent and reported regression results.|Historical suites and environments differ|Clean Mac run below with pinned dependencies|Pending independent rerun on identical SHA|RV-115|
|RV-102|P1|Metric Presentation Labels|Validate metric labels, units and semantic consistency.|Source labels mix clock and pace concepts|Contract fixtures and road detail comparison|Partial. Total Time and effort equivalence unresolved|RV-123, RV-124, RV-125|
|RV-103|P0|COROS Sport Mapping|Expand evidence-backed sport mapping and document unresolved codes.|Provider code evidence limited|Four verified codes retained with unknown fallback per METRICS|Open for additional verified mappings|RV-114, RV-120|
|RV-104|P0|Sport-specific Metric Applicability|Distinguish applicable, unavailable and not applicable metrics.|Missing values have sport-dependent meaning|Scoped quality API and contract fixtures distinguish applicability|Partial. Unknown sports and unsupported fields remain|RV-119|
|RV-105|P1|Data Sync Center UX|Improve sync progress, coverage, status and controls.|Backlog and progress hard to distinguish|History controls and selected queue priority tested, sync view rendered|Partial. Sustained backlog UX pending|RV-122|
|RV-106|P2|Timezone Consistency|Validate local dates, calendar and analytics timezone handling.|Date boundaries depend on timezone|IANA start date and period tests per ANALYTICS|Partial. Travel and zone transitions need end-to-end checks|—|
|RV-107|P1|MCP Session Reuse|Validate session reuse and request efficiency.|Setup recurs between jobs|Within-job reuse observed and fixture tested|Partial. Cross-job expiry safety unverified|RV-097, RV-116|
|RV-108|P1|Overview Health Intelligence|Validate approved health intelligence information hierarchy.|Sparse health readings limit hierarchy review|Overview smoke passed|Pending hierarchy review with representative signals|—|
|RV-109|P1|Activity Feed Card Experience|Validate card-based activity feed rather than table-first presentation.|Flat rows obscured activity context|Default cards, filters and keyboard navigation smoke|Scoped pass for tested layouts. Long lists pending|RV-117, RV-127|
|RV-110|P1|Social Recap Design|Validate approved social-first recap design.|Export hierarchy needs design review|Preview and three PNG formats smoke tested|Pending social design approval|RV-121|
|RV-111|P0|Essential Enrichment Lag|Reduce the gap between discovery and essential enrichment.|Discovery can outpace detail reads|Essential queue and targeted promotion tested, bounded enrichment observed|Open. Fresh-event lag unmeasured|RV-094, RV-095, RV-098, RV-113|
|RV-112|P0|Live Lap Parser Revalidation|Validate corrected parser against bounded live COROS responses.|Prior fixture fixes lacked provider validation|One live paired road response reconciled with summary and split arithmetic|Scoped pass for that structure only|RV-096, RV-126|
|RV-113|P1|Sync Budget Balance|Balance discovery and enrichment without starvation.|Shared budget can delay enrichment|Priority, retry and history tests passed|Partial. Sustained fairness unproven|RV-098, RV-111|
|RV-114|P0|Limited Sport-code Coverage|Resolve or explicitly document the four-code mapping limitation.|Only four provider codes verified|METRICS documents evidence boundary, unknown fallback retained|Scoped pass for documentation only. Expansion under RV-103|RV-103, RV-120|
|RV-115|P1|Independent Regression Reproducibility|Resolve dependency and environment discrepancies.|Earlier environment lacked fitdecode|Clean setup with pinned fitdecode passed current suite|Pending independent replication. Historical environment unknown|RV-101|
|RV-116|P1|RV-097 Disposition|Explicitly resolve or link RV-097 with RV-107.|Earlier handshake item overlapped reuse|SYNC_REVIEW measures setup and documents reuse limits|Disposition recorded. Efficiency remains open|RV-097, RV-107|
|RV-117|P2|Activity Feed Pagination UX|Validate pagination usability as activity history grows.|History growth increases navigation cost|Paginated feed rendered in smoke|Pending high-volume navigation and focus checks|RV-109|
|RV-118|P1|Schema Version Documentation|Reconcile reported SQLite v6 with source schema v7.|Legacy v6 references persisted|Runtime v7 confirmed, legacy backup compatibility retained|Scoped pass for current version. No schema change|—|
|RV-119|P1|Data Quality & Applicability Labels|Do not confuse provider limitations with adapter limitations or missing imports.|Missing source and unsupported adapter can look alike|Quality states documented and fixture tested|Partial. Provider absence needs explicit evidence|RV-104|
|RV-120|P1|Canonical vs Presentation Registry|Separate canonical sports from Race, Recovery, Sleep and presentation groups.|Presentation groups can distort sport counts|Sport cohorts and separate manual race context tested|Partial. Wider taxonomy review pending|RV-103, RV-114|
|RV-121|P2|Social Recap 9:16 Layout|Validate spacing and layout for portrait social exports.|Portrait spacing depends on content|9:16 export exercised in PNG smoke|Pending visual review of dense layouts|RV-110|
|RV-122|P2|Mobile Data Sync Center|Improve mobile hierarchy and progressive disclosure.|Narrow controls can crowd progress|Mobile sync view passed width smoke|Pending progressive disclosure usability review|RV-105|
|RV-123|High|Lap distance normalization.|See approved finding and scoped checks|Raw lap distance without units|Explicit conversions and paired road contract. Live and synthetic agreement|Partial. Other unlabeled sports remain hidden|RV-102, RV-124, RV-125|
|RV-124|High|Duration and Pace formatting.|See approved finding and scoped checks|Raw clocks and pace|Shared clock and pace formatter. Road detail checked against local reference|Scoped pass. Other source variants require evidence|RV-102, RV-123, RV-125|
|RV-125|High|Activity, Moving and Elapsed semantics.|See approved finding and scoped checks|Activity and moving labels mixed|Separate observation and context. Fallback and missing cases tested|Partial. Provider Total Time and effort terminology need verification|RV-102, RV-123, RV-124|
|RV-126|High|Lap type and aggregate classification.|See approved finding and scoped checks|Duplicate group and numeric modes|Group arithmetic checked. Explicit steps supported, neutral fallback|Partial. Numeric step meanings unconfirmed|RV-096, RV-112|
|RV-127|Medium|Overview and Activity Feed cards.|See approved finding and scoped checks|Flat activity rows|R02 recent cards and paginated feed. Browser navigation, filters and keyboard checked|Scoped pass for tested sports|RV-109|
|RV-128|Medium|Activity Detail hierarchy.|See approved finding and scoped checks|No context hierarchy|Six areas and discrete recovery samples. Local render and keyboard checks|Partial. Limited exercise and structured workout evidence|—|
|RV-129|Low|Metric Icon System.|See approved finding and scoped checks|Inconsistent reading labels|Metric layer and 16 icon mappings, build and mobile smoke|Pending owner visual review|—|
|RV-130|Low|GPS Route Preview.|See approved finding and scoped checks|No verified route source|Unavailable state checked. No maps or GPS export|Deferred until approved verified coordinates exist|—|
|RV-131|Medium|Training Effect visualization.|See approved finding and scoped checks|Effect labels absent|Source numeric readings verified against private reference|Partial. Provider classes and scale boundaries unverified|—|
|RV-132|Medium|Sport-specific metric layout.|See approved finding and scoped checks|One layout for all sports|Run, strength, swim and unknown fixtures rendered|Partial. Stroke, sets and cycle cadence need adapters|—|
|RV-133|High|COROS App ground-truth regression.|See approved finding and scoped checks|No independent app-to-source reconciliation|Road sample matched within documented scope. See ANALYTICS.md|Partial. More sports and semantic labels pending|—|
|RV-134|Medium|Optional Workout Type, None default.|See approved finding and scoped checks|Intent absent|Null, explicit other, change and clear tested|Scoped pass for manual edits|RV-135, RV-136, RV-137|
|RV-135|High|Context-aware Metric Presentation.|See approved finding and scoped checks|Time denominator ambiguous|Single context function shared by cards and detail, cohort tests|Partial. Structured main sets cannot be asserted without evidence|RV-134, RV-136, RV-137|
|RV-136|High|Race Mode.|See approved finding and scoped checks|Elapsed substitution risk|Synthetic race, simulation, zero and missing inputs tested|Partial. Official event validation remains separate|RV-134, RV-135, RV-137|
|RV-137|Medium|Manual Workout Type Override.|See approved finding and scoped checks|Edits at risk during sync|Scoped preference history, refresh, new DB connection and browser reload tested|Pending live user edit over subsequent source revision. No real classifications changed|RV-134, RV-135, RV-136|

## 004F · Architect request, future blockers

The 44 dispositions above remain the baseline. Open limitations carry forward.

|ID|Priority|Definition|Related|Implementation and validation|Evidence and limitation|Disposition|
|---|---|---|---|---|---|---|
|RV-138|P0 cloud|No Linux secure credential storage|RV-139|Existing OS vault only, source reviewed|backend/platform_store.py, no secure Linux implementation validated|Block 004G deployment, accepted local scope unaffected|
|RV-139|P0 cloud|Local-only network and authentication|RV-138|Loopback controls retained, no cloud identity|backend/app.py and test_loopback, no remote authorization|Block 004G deployment, accepted local scope unaffected|
|RV-140|P1 local|Layer status cannot certify completeness|RV-094, RV-111, RV-119|004F code inspection and scoped profile check. backend/ingest.py writes partial for successful Detail and Lap|Field counts and layer states separated in center. No complete response contract|Keep open, require source-specific completeness criteria|

### 004F evidence updates

All preceding definitions, priorities, provenance, related IDs and limitations carry forward. Treat the original disposition column as the recommended disposition where no update follows. No full closures. Earlier sparse power concerns reflect historical evidence. Current applicable running power fields are present in the bounded sample.

- RV-098, RV-105, RV-111, RV-113, RV-122 · history subtraction, opt-in continuation, queue ageing and mobile layer counts implemented. test_history covers window overlap, budget suspension and renewal. Live progress and sustained fairness pending.
- RV-094–096, RV-100, RV-102–104, RV-112, RV-114, RV-119–120, RV-123–126, RV-131–133 · test_contract and test_revision2 plus field audit. Separate effort semantics, mixed lap coverage and unknown codes. No new provider mapping or step confirmation.
- RV-099, RV-108–110, RV-117, RV-121, RV-127–129, RV-134–137 · mobile-smoke.mjs, activity-smoke.mjs and test_workouts cover navigation, synthetic reload, context and pagination. Owner design review, live edits over new revisions and high-volume navigation remain open. GPS RV-130 stays deferred.
- RV-101 and RV-115 · independent review received. See KNOWN_LIMITATIONS.md and 004F.md. Dependency pin verified locally. Independent environment parity remains pending.
- RV-097, RV-107 and RV-116 · no cross-job reuse claim. RV-106 and RV-118 retain previous date and v7 scope.

### 004F Revision 02 · Architect proposals evaluated

|ID and priority|Definition and cause|Related|Implementation and validation evidence|Disposition|
|---|---|---|---|---|
|RV-140 P1|Legacy layer flags conflate storage and full interpretation|094, 111, 119|Scoped endpoint projection. test_contract, sealed reference and local aggregate inspection in 004F_R02.md|Partial. Paired road distance/time only. Full Detail and other sports unresolved|
|RV-141 P0 local|Initial throughput limited by shared rolling budget and setup cost|097, 107, 111|Release bound and actual ledger restart verified. No new live window|Blocked on capacity and measured throughput|
|RV-142 P1|Initial and daily workloads compete for the same slots|113, 141|Separate scheduling policies, common governor and ageing. Synthetic overlap and renewal tests|Open until sustained fairness observed|
|RV-143 P1|No reliable historical progress estimate across unknown density and backoff|098, 105, 141|Counters, empty windows and earliest eligibility in Sync Center. Synthetic progress and controls verified|Partial. Await observed throughput, no completion ETA|

## 004F R03 · current dispositions under PO-004F-01–04

|RV|Disposition|Evidence or next review|
|---|---|---|
|140|Partial|Only scoped road distance and duration meet narrow criteria. Preserve partial detail and lap flags.|
|141|Deferred live|Budget exhaustion and restart demonstrated. Measure actual throughput separately.|
|142|Open|Shared allowance remains. Observe fairness over sustained competing work.|
|143|Partial|Progress, empty windows and resumption demonstrated. No reliable ETA.|
|144|Implemented, browser PASS|Today P0 above weekly load and compact recent links. Two labelled profiles and missing-data assertions.|
|145|Improved|Date controls collapse. Search and sport remain visible. Review density on device.|
|146|Improved|Essentials precede classification. Further editing separation deferred for visual review.|
|147|Implemented|Coach is the default name. AI remains an optional setting.|
|148|Implemented|Error and layer diagnostics expand separately from status and controls.|
|149|Improved|Portrait recap heading and spacing adjusted. Further composition polish deferred.|
|150|Implemented, contract PASS|Shared Glyph and paint geometry and tokens. All 13 groups and Core alias tested.|

Browser coverage and synthetic boundaries are recorded in [R03](004F_R03.md).

## 004G · private preview

RV-138 implemented for POSIX with detached secrets and atomic encrypted storage. RV-139 has a separate owner login, strict host and origin, short server session and no provider access. Both remain conditional on actual ARM64 service, credential delivery, private TLS and perimeter verification. RV-140–143 remain as in R03.

## 004G technical closure review · engineering evidence

|Finding|Evidence reviewed|Disposition and exit condition|
|---|---|---|
|RV-138|[Linux ARM64 CI](https://github.com/ray-tq/cobodi/actions/runs/51561106074) exercised encrypted restart, wrong owner, tamper, missing key, permissions, deletion and interrupted replacement.|Conditional for engineering. Before deployment validate actual service-account key delivery, separation, rotation and recovery. Root compromise remains a risk.|
|RV-139|Synthetic owner login, expiry, logout, bad cookie, invalid Host and Origin, missing Origin, throttling, provider denial and Uvicorn loopback. Local host policy remains restricted.|Conditional for engineering. Real HTTPS, proxy identity, remote perimeter and physical-device access unverified. Require an authenticated device and isolation review before a new access path.|
|Recovery and sync|Synthetic SQLite snapshot restore retained 48 ledger entries. The preview rejects cloud sync ownership.|No cross-host cutover, independent disaster recovery or live provider claim. Retain Mac ownership.|
|RV-140–143|No additional live evidence.|Retain partial completeness, deferred throughput, open fairness and partial ETA. Preserve earlier findings and all 14 readiness classifications.|

Hosted macOS was cancelled for runner capacity on the baseline. Keep this separate from application failures and check [current CI](https://github.com/ray-tq/cobodi/pull/5/checks) before merge.

## 004H · incremental register

Carry forward RV-094–137 individually with their existing dispositions. RV-138/139 remain conditional for deployment. RV-140–143 remain partial/deferred/open as recorded. RV-144–150 retain R03 dispositions. This review neither bulk closes them nor changes provider contracts.

|ID|Priority|Evidence|Disposition|
|---|---|---|---|
|RV-151|P1|A browser submitted a same-origin login without the expected Origin under no-referrer. Direct request tests had supplied it manually.|Fixed via same-origin referrer policy on protected forms, retaining exact Origin checks. Chromium login and logout exercised. Verify other browsers separately.|
|RV-152|P1|Browser emulation cannot prove a phone's trust setup, physical gestures, installation and standalone lifecycle.|Keep open by device. Mobile web is the fallback only over a verified connection.|
|RV-153|P2|Preview is read-only. Existing local mutation controls may be visible but requests are denied.|Deferred affordance improvements. No production write permissions in this preview.|

### 004H final review under PO-004H-02

- RV-152 is deferred with no device PASS. RV-151 retains its browser-only verification. RV-153 stays open. Earlier findings and their limits remain in force.
- RV-154 · P1. At cleanup the HTTPS process was gone but the temporary key, code and database still existed. [Verified disposal](CLEANUP_004H.md) resolves this session. Robust cleanup after interrupted processes remains open before any future device preview. Do not assume that a timeout alone removes files.

## CB-002-000 · open engineering findings

- RV-155 · Legacy summary/detail normalization can map generic duration to workout time. No analytical moving/activity substitution. Require independent endpoint and clock fixtures before broader use.
- RV-156 · List parser can discard unknown distance labels. Missing and unverified may share a stored null. Retain explicit uncertainty until source evidence and reviewed parser changes distinguish them.
- RV-157 · Current IDs protect revisions, but different IDs may describe one event. Provider scan dates and display days can differ. Before period claims reconcile identities and boundary days independently. No automatic fuzzy merging.

All earlier limitations continue, including RV-154 remediation before another device preview.

## CB-002-001 V1 · Running-first

RV-154 remains open before device preview. RV-155 isolated from elapsed pace, legacy semantics unresolved. RV-156 new list rows distinguish absent distance label and unverified distance label, old nulls remain ambiguous. RV-157 current revision selection, duplicate interval flags and local calendars tested. Distinct event identity and provider boundaries remain open.
