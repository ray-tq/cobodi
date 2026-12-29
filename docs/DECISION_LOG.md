# CB-001-004D-GIT · decisions
|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|Before 004E|Recovery|Personal public cobodi, main and develop, feature and fix branches, Actions|Trace history|Local archives|Public source only|Disclosure risk|Approved|
|Architect Recommendation|Public exposure|Privacy|Local scan, public docs and synthetic examples|Exclude records|Publish snapshots|Private notes stay local|Separate maintenance|Adopted|
|Architect Recommendation|Solo maintainer|Review|PR, CI, protected branches, alpha and checkpoint tags|Rollback|Direct commits|Traceable releases|Additional checks|Requested|
|User Requirement|Device loss|Local recovery|Encrypted backup and restore|Preserve local control|Cloud|No hosting|User manages password|Implemented|
|Engineering Decision|Live writes|Consistency|SQLite online copy, scrypt and AES-GCM, in-memory validation, safety copy|Authentication and rollback|File copy|Single process|Memory overhead|Implemented|
|Engineering Decision|Credential separation|Account safety|Exclude vault and reject secret-bearing records, compare all connection IDs|Avoid cross-account restore|Import everything|May require reauthorization|No cross-device merge|Implemented|
|Architect Recommendation|Retention|Repeatable recovery|Optional daily and pre-upgrade snapshots, 7 daily and 4 weekly, explicit cleanup|Avoid silent deletion|Automatic purge|Windows DPAPI|Disk usage|Configurable|
|Technical Constraint|Automation|Local operation|Windows worker only, single process, UTC days|No hosted service|External scheduler|Host must run|Missed offline days|Documented|
|Engineering Decision|Public history|Privacy|Use neutral project author and CRLF normalization, keep internal docs ignored|No personal author metadata|Publish prior notes|Reviewed manifest|Manual updates|Adopted|
|Open Question|Distribution|Ownership|License pending, exclude uncertain assets, verify platform rules before relying on protection|Avoid assuming grants|Apply default license|No grant selected|Limited reuse|Open|
|Open Question|Local operations|Recovery|Owner selects recovery phrase and local subfolder|No shared secrets|Fixed password|Manual configuration|Loss risk|Open|

## Windows ↔ macOS
|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|Two computers|Continue development|Shared Git branch and handoff|Recover context|Chat only|Portable context|Manual updates|Implemented|
|Architect Recommendation|OS-bound secrets|Secure startup|OS vault, CI across three OSes, portable backup|Keep local control|Copy profile|Separate authentication|No session transfer|Mock tested|
|Technical Constraint|Windows DPAPI|Preserve authorization|No cross-OS decryption|Git omits DB and chats|Copy runtime|Independent profiles|Setup per device|Documented|
|Engineering Decision|Keychain|No plaintext|keyring 25.7.0 macOS backend, AES-GCM, shared Python bootstrap|Keep Windows unchanged|Shell secret arguments|Requires login Keychain|Device verification pending|Implemented|
|Engineering Decision|Different IDs|Preserve owner|Restore only to new offline archive across hosts|No account mixing|Merge into live DB|Read-only view|No continuous sync|Synthetic tested|
|Open Question|Owner Mac|Final verification|Confirm hardware, authorization and transfer destination|Cannot infer remotely|Assume compatibility|Owner review|Live validation pending|Open|

## macOS Live Validation Review · Addendum 01

|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|Engineering Decision|Host versions differ|Repeatable development|Use workspace-local ARM64 Python and Node with project venv|Protect other projects|Replace host runtimes|Session-scoped PATH|Extra disk and activation step|Installed|
|Engineering Decision|Mock-only vault coverage|Validate real storage safely|Redirect vault calls to a disposable Keychain service across processes|Protect existing accounts|Use production service|Tests native encryption and retrieval|Does not test provider consent|Validation scope|
|Technical Constraint|Device-specific secrets|Review backup portability|Use synthetic isolated archive and same-owner restore tests separately|Preserve account boundaries|Copy active profile|No credential transfer|No continuous sync|Retained|
|User Requirement|Context recovery|Preserve coaching scope|Record fixed and open goals, constraints, proactive evidence discovery and detailed prescriptions in PRD|Keep future acceptance criteria visible|Rely on chat|Guides later design|Requires separate approval|Deferred|
|User Requirement|Provider strategy|Keep core accessible|Skill-first, Free-first, optional multi-provider BYOK AI and COROS-first activity integration|Preserve user choice|Mandatory cloud service|Core stays independent|More future adapters|Deferred|
|User Requirement|RV-097 handshake cost|Assess RV-107 reuse|Keep live E2E in 004E|Offline tests cannot measure live overhead|Close from mocks|No live requests here|Residual latency unknown|Open|
|Architect Recommendation|Context review approved|Control progression|Stop at Mac review before 004E or merge|Separate readiness from rollout|Advance automatically|Preserve existing baseline|Requires review|Pending|

## Final Repository Review

|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|Repeated manual transfers|Resume across machines|Use ENGINEERING_HANDOFF.md on GitHub and enforce updates in AGENTS.md|One current entry point|Send ZIP reports|History follows commits|Requires branch synchronization|Adopted|
|Architect Recommendation|Mac validation completed|Bound acceptance to tested scope|Accept ARM64 synthetic checks and isolated native Keychain|Evidence covers local readiness|Require live provider now|Proceed to repository review|Live E2E remains separate|Approved within scope|
|Engineering Decision|Public repository|Trace evidence safely|Link implementation CI and PR checks, summarize UI results|Avoid private artifacts and self-referencing hashes|Upload local evidence|Reviewers can reproduce checks|Local screenshots remain private|Adopted|
|Open Question|Final repository review|Control integration|Await explicit owner decision on PR #1|Preserve approval gate|Merge immediately|develop unchanged|Separate approval needed|Pending|

## Closure and Mac activation

|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|PO-GIT-01 · approved final review|Stable shared baseline|Merge PR #1 into develop|Reviewed head passed all three jobs|Leave branch open|Baseline 212710f, main unchanged|Promotion remains separate|Merged|
|User Requirement|PO-COROS-01 · second device|Independent Mac consent|Prefer existing public client, preserve callback, scopes, state and S256|Keep credentials device-local|New registration requires separate approval|Mac Keychain vault after consent|Requires approved configuration and browser login|Approved, blocked on configuration|
|User Requirement|PO-DATA-01 · empty Mac profile|Rebuild from source|Bounded direct COROS reads after verified consent|Avoid cross-device profile mixing|Windows database migration|No database merge or continuous sync|Incomplete history and potentially shared provider quota|Pending authorization|
|User Requirement|PO-LICENSE-01 · distribution undecided|Preserve owner choice|Defer license selection|No license terms approved|Select license now|No new distribution grant|External contributions remain on hold|Deferred|
|Technical Constraint|Independent local schedulers|Respect provider limits|Preserve per-tool eligibility and budgets, stagger polling where possible|Two hosts may share quota|Concurrent unrestricted polling|Avoid automatic backfill|Coverage can lag|Retained|
|Engineering Decision|Protected develop|Publish closure evidence|Use a separate documentation PR|Keep approved merge immutable|Direct push|Traceable review|Separate merge decision|In review|
|Open Question|Client metadata absent|Confirm reuse eligibility|Validate the existing registration before authorization|Discovery alone cannot verify an individual client|Assume portability|Preserves the Windows session boundary|Activation waits for owner-controlled transfer|Open|


## Independent macOS activation · supersedes the PO-COROS-01 reuse blocker

|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|Existing client unavailable|Authorize Mac independently|Register exactly one public client with unchanged approved scope and no retry|Proceed without Windows access|Wait for secure transfer|Independent consent and local vault|Separate lifecycle and possible shared limits|Completed once|
|Engineering Decision|Historical helper quarantined registration|Validate without another POST|Use discovery and runtime metadata checks before local activation|Approved OAuth scope matched and code default applies|Leave pending|Original callback and S256 preserved|Registration helper discrepancy remains|Verified through live consent and restart|
|Engineering Decision|PO-DATA-01 authorization available|Check initial sync|Bounded automatic recent read and manual repeat|Verify storage and deduplication|Historical scan|No database transfer|Partial detail and lap coverage|Verified within scope|


## 004E V2

|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|004E stage 0|Evidence-based readiness|Start 004E from protected develop on a dedicated branch|Approved baseline verified and Mac runtime healthy.|Defer stage|SQLite integrity ok, schema 7, verified connection and automatic reconciliation, no migration|Audit provider units and historical evidence before projection.|Review|
|Engineering Decision|004E stage 1|Evidence-based readiness|Require paired group arithmetic and independent summary agreement. Classify unsupported import adapters separately|Scoped road lap normalization, summary extensions and field quality added.|Defer stage|29 synthetic contract, typed, revision and projection cases passed. No migration|Validate bounded sync and reproject private evidence. Numeric step codes and other sport units remain open.|Review|
|Engineering Decision|004E stage 2|Evidence-based readiness|Keep v7 wire priorities and per-session validation. No additional provider tools|Historical batches retain remaining essential enrichment and skip persisted layers on retry.|Defer stage|31 synthetic sync/history/revision tests passed. Encrypted snapshot verified before atomic local reprocessing. One bounded live window verified. SQLite v7 unchanged|Implement context-aware R02 cards, classification and details. Keep session expiry and new-event latency open.|Review|
|Engineering Decision|004E stage 3|Evidence-based readiness|Keep user annotations under owner preferences keyed by source and connection. Preserve null versus Other and never substitute moving time for race elapsed|Default R02, sport cards, six detail areas, metric icons, local workout edit history and race context implemented.|Defer stage|Build, TypeScript, 5 app and workout tests, synthetic browser smoke including race reload and three PNG sizes, local live UI at three widths passed|Validate analytics by time basis. Numeric lap modes remain neutral. No GPS or unsupported coaching.|Review|
|Engineering Decision|004E stage 4|Evidence-based readiness|Retain revision history, reject ambiguous totals from individual display, use measured paired times for aggregate pace|Separate time cohorts, paired pace, long-run series and typed revision equality verified.|Defer stage|26 analytics, contract, history, workout and projection tests passed. Live reference matched within documented scope|Complete readiness matrix and clean validation. Full history, step labels and adjusted versus effort semantics remain open.|Review|
|User Requirement|004E approval|Local-first display|Default R02, optional workout type, elapsed race basis|Explicit user intent|Automatic classification|Manual overrides preserved|No inferred race result|Implemented|
|Architect Recommendation|Phase boundary|Assess capabilities separately|Require evidence and independent approval for Phase 2|Avoid false readiness|Blanket sign-off|Capability matrix|More validation required|Pending review|
|Technical Constraint|Limited observations|Preserve source semantics|Keep ambiguous units, effort equivalence and steps unverified|Provider labels vary|Global conversion|Neutral laps remain|Less detail outside confirmed variants|Retained|
|Engineering Decision|User-selected activity|Prioritize existing work|Promote only queued essential jobs while retaining v7 accounting|Honor retry and budget|Immediate standalone provider request|No new tool or registration|Cannot recreate completed work|Tested|
|Open Question|Missing older review definitions|Preserve stable IDs|Reserve unresolved IDs pending source register|No attributable evidence|Invent labels|No false closure|Review incomplete|Open|
|Engineering Decision|004E stage 5|Evidence-based readiness|Limit positive readiness to scoped observed analytics and keep private evidence local|Fourteen capability reviews, assessment input v1, findings register and budget-preserving selected priority implemented.|Defer stage|Stage 4 clean install 137 tests passed. Priority follow-up 45 targeted cases passed. No schema migration|Recheck clean regression and CI, then await Final Architect Review. See docs/READINESS.md and docs/FINDINGS.md. Do not enable Phase 2.|Review|
|Architect Clarification|Historical definitions unavailable in Git|Preserve review continuity and prevent lost requirements|Adopt Clarification 01 for RV-094–122 in 004E|Restore traceability without claiming original provenance|Leave missing IDs unresolved indefinitely|Supersedes the missing-register question and enables evidence-based disposition|Original wording cannot be verified. Preserve stronger sources and escalate conflicts|Issued for this checkpoint|

## 004F · Product Owner decision register

|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|Independent review|Close 004E|PO-004E-01 conditional acceptance and PO-004E-02 merge to develop|Local alpha supported|Hold branch|Carry open findings|No general readiness|Approved and merged|
|User Requirement|Desktop density|Phone use|PO-004E-04 mobile-first shared app|Prioritize touch|Desktop first|Reorder routes|Review discoverability|Approved|
|Architect Recommendation|Incomplete history|Progress without waiting on provider|PO-004E-03 data alongside PO-004E-04 UX|Independent fixtures|Serial work|Parallel validation|Separate verdicts|Approved|
|Engineering Decision|Existing Next app|Consistent metrics|Reuse services and components|Avoid divergent calculations|Separate frontend|Keep routes|Shared release cycle|Within approved scope|
|Technical Constraint|Local vault and host|Safe future access|PO-004E-05 defer cloud to 004G|Authentication absent|Expose local API|No deployment|Loopback only|Future feasibility approved|
|User Requirement|Installable experience|Private device access|PO-004E-06 defer PWA and device validation to 004H|Cache design needed|Immediate service worker|Simulation only|No offline install|Future scope approved|
|Open Question|Future platforms|Portability|Native framework undecided|Device review pending|Select now|No native build|Revisit later|Open|
|Engineering Decision|004F stage 1|Evidence-based readiness|Keep cloud and PWA future only|004E closed and approved roadmap recorded|Defer stage|Exact merge tree and CI verified|Measure current data and navigation|Review|
|Engineering Decision|004F stage 2|Evidence-based readiness|Keep exact dates, counts and images private|Current read-only baseline and mobile design recorded in docs/004F.md|Defer stage|Integrity OK, foreign key check clear, aggregate counts reconciled|Bound historical work and build shared navigation|Review|
|Engineering Decision|004F stage 3|Evidence-based readiness|Subtract scanned days and age historical work after one hour. Continuous mode opt-in only|Shared mobile dock, dedicated feed, profile, coach and budget-aware rolling backfill|Defer stage|11 history cases and TypeScript passed|Validate metric semantics and mobile states|Review|
|Engineering Decision|004F stage 4|Evidence-based readiness|Keep effort semantics unresolved and expose layer coverage independently|Mobile detail, Today, recap privacy, sync diagnostics and field semantics validated|Defer stage|Contract 3 passed. Chromium navigation across eight viewports and existing smoke passed separately|Clean install and CI verification|Review|
|Engineering Decision|004F stage 5|Evidence-based readiness|Keep all fourteen capability classifications unchanged pending stronger evidence|Regression, mobile lap cards, chart inspection, readiness and future deployment dependencies reviewed|Defer stage|Clean Mac backend 141 passed, refreshed build and eight simulated viewport checks passed|Check final head and submit gate matrix for review|Review|
|Engineering Decision|004F stage 6|Evidence-based readiness|Preserve background limit and wait for live evidence|Final Architect Review and Mobile/Data Readiness Gate. Data blocked on live progress, UX conditional|Defer stage|Combined smoke and TypeScript passed. See docs/004F.md and current PR checks|Await Architect and Product Owner review of PR 4. No merge or new phase|Review|
|Architect Recommendation|004F blocked with unchanged coverage|Reliable data and independent mobile review|Separate initial and daily scheduling under one governor|Different workloads need distinct priorities|Single policy|Visibility and potential throughput|More scheduling complexity|Revision proposal, no provider expansion|
|Technical Constraint|Background ledger full|Respect provider limits|Retain internal 48 rolling reads and existing exceptions|Provider quota partially unknown|Increase allowance|No bypass|Backfill waits|Retained|
|Engineering Decision|No verified account boundary|Bound initial work|365 days configurable|Finite resumable first range|Assume entire history|Preserve current queue|Older ranges may be needed|Documented|
|Open Question|Unknown batching capability|Safe throughput|Defer budget and multi-ID changes|No authorized evidence|Assume support|Keep current reads|Throughput uncertain|Open|
|Engineering Decision|004F stage R02|Evidence-based readiness|Keep legacy layer flags and expose separate contract assessments|Revision 02 Architect Review. Initial sync waiting on budget. Mobile evidence ready for review|Defer stage|15 history and 3 contract cases passed, build, TypeScript, 8 viewports, simulated Sync Center and live restart verified|Observe eligible live window and await review of PR 4|Review|
|Engineering Decision|004F stage R02-final|Evidence-based readiness|A disabled allowance has no predicted opening time|Revision 02 Architect Review. Zero-budget release time corrected|Defer stage|17 targeted sync cases passed after correction. See exact head CI|Preserve live queue and await Architect Review of PR 4|Review|
|Engineering Decision|004F stage R02-UI|Evidence-based readiness|Show current eligibility instead of competing scan labels|Revision 02 Architect Review. Single history status and scan attempt count|Defer stage|Mac regression 145 passed, build and three waiting-state panels verified|Await live history capacity and independent mobile review. Leave PR 4 open|Review|
|Engineering Decision|004F stage R02-portability|Evidence-based readiness|Release fixture handles explicitly across platforms|Revision 02 Architect Review. Close reopened test connection before Windows cleanup|Defer stage|All 15 history tests passed after explicit close|Verify final PR 4 checks and await review. Preserve existing queue|Review|
|User Requirement / Product Owner Decision A · PO-004F-01|Live budget exhausted|Proceed without waiting|Accept synthetic mechanism evidence|Separate engineering and coverage|Wait for live retrieval|Removes live closure dependency|Operational evidence outstanding|Approved|
|User Requirement B · PO-004F-02|Mobile review|Guide daily decisions|Prioritize health, performance, target, Coach and workout|History has its own feed|Keep activity-first|Reusable Today cards|Unavailable inputs stay visible|Approved|
|Architect Recommendation C|Target gap needs context|Transparent comparison|Target elapsed time divided by compatible current estimate × 100|Auditable uncapped ratio|Gap alone|Show relative performance|No probability or race forecast|Implemented|
|User Requirement D · PO-004F-03|Screen drift|Recognizable sports|Share approved registry and tokens|Same identity on canvas and SVG|Separate assets|Contract test all 13|Context changes limited to size and spacing|Approved|
|User Requirement · PO-004F-04|Review findings|Bound revision|Require Today and shared icons, prioritize remaining polish|Avoid redesign|Defer all UI|Targeted changes|Visual refinements remain|Approved|
|Technical Constraint|Limited verified inputs|Avoid false claims|Leave unverified capabilities unavailable|No validated prediction model|Broader provider access|No new permissions|Sparse actual profile|Active|
|Open Question|R03 review|Close revision|Does PO accept residual visual work and separate live follow-up?|Preserve explicit approval|Request focused revision|PR remains open|No automatic merge|Pending|
|Engineering Decision|004F stage R03|Evidence-based readiness|Keep presentation samples in the disposable app and replay temporary history responses for UI evidence|Final Architect Review and Demo Acceptance. Synthetic history, Today A and B, target comparison and 13 shared icons implemented.|Defer stage|Local regression, TypeScript, build, browser and public index checks detailed in docs/004F_R03.md. Verify hosted results by SHA on PR 4|Await Architect and PO review. Keep PR open. No next phase.|Review|

## 004G · Decisions (trigger includes why now)

|Class and ID|Trigger / timing|Need|Decision|Rationale|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement A · PO-004F-05/06|R03 accepted|Close mobile milestone|Merge reviewed PR into develop|Approved limited scope|Wait for live history|004F Conditional PASS|Carry RV-140–143|Approved and merged|
|User Requirement B · PO-004F-07|Mac downtime|Independent mobile runtime|Start private cloud preparation|Test continuity|Local only|Research and synthetic implementation|More maintenance|Preparation approved|
|User Requirement C|Hosting evaluation|Free-first|USD 0 recurring target|Avoid billing surprises|Paid service|No auto-upgrade|Capacity uncertain|Required|
|User Requirement H|Private records at risk|Control publication and cost|Separate approval before provisioning, registration and migration|Minimize exposure|Automatic deployment|Authorization gate|Extra review|Required|
|Architect Recommendation D|Hosting shortlist|Durable free compute|Evaluate OCI A1 Singapore|Persistent disk and headroom|Google e2-micro or Mac|Console verification required|Capacity and idle risk|Candidate only|
|Architect Recommendation E|Local trust boundary|Private mobile access|Overlay HTTPS plus owner login|Two checks|Public ingress|Restrict devices|Overlay dependency|Proposed|
|Engineering Decision G|Shared budget|Prevent double reads|Keep Mac sole owner and fence preview|No distributed coordination|Active-active|No cloud reads|Backfill still Mac-dependent|Implemented policy|
|Open Question|Before signup|Confirm cost and OAuth|Defer region, provider, authorization and transfer selection|No tenant evidence|Remain local|No cost incurred|Live gate pending|Open|
|Engineering Decision F|Linux has no DPAPI or Apple Keychain|Vault recovery across restarts|AES-GCM with detached 256-bit credential and restricted state|Reuse established library|Host keyring|POSIX-only preview|Root access remains trusted|Implemented, synthetic|
|Engineering Decision|Private preview|Authenticate owner separately from network|One high-entropy login and short server session|No signup or passwords in SQLite|Overlay alone|Read-only preview only|Login invalidates prior session|Synthetic validation|
|Engineering Decision|Rehearse releases now|Maintainable isolated runtime|Native single-worker systemd and SQLite v7|Use existing architecture|Container|Versioned service and restore checks|Supervisor and ARM64 still unverified|Prepared|
|Technical Constraint|Deployment gate|Verify OS compatibility|Add standard public Ubuntu ARM64 checks|Avoid inferring Linux support from Mac|x86 only|CI matrix expanded|No live systemd proof|Review at PR head|
|User Requirement / Product Owner Decision · 004G deferral|Account verification competes with current product priorities|Continue core COBODI development|Defer provider selection and deployment, retain local Mac runtime|Preserve portable engineering and prioritize product features|Continue signup and provisioning|Hosting removed from immediate path|App and Auto Sync depend on Mac uptime|Approved|
|Architect Recommendation|Mobile validation should proceed independently of hosting|Evaluate real-device UX safely|Plan Mac-hosted synthetic mobile checks|Reuse local runtime and preserve boundaries|Wait for cloud|004H can be planned separately|Device-specific connectivity must be validated|Proposed only|
|Technical Constraint|No verified cloud configuration|Preserve evidence limits|Keep cloud OAuth, free eligibility and independent runtime unverified|CI covers synthetic engineering only|Assume portability|Keep live gates open|No Mac-independent service|Deferred|
|Open Question|Only if hosting reopens|Determine deployment viability|Which eligible provider, supported OAuth callback and Mac-off validation plan can be approved?|Requires current evidence|Continue locally|Reassess before provisioning|No provider selected|Deferred|
|PO Decision D1 PO-004G-C01|Preparation complete|Preserve progress|Accept technical closure conditionally|Foundation ready|Deploy now|Close engineering|Operational gaps retained|Approved|
|PO Decision D2 PO-004G-C02|PR #5 reviewed|Establish baseline|Merge into develop|Verified SHA and CI|Keep open|004H branch|Retain deferred findings|Approved and merged|
|PO Decision D3 PO-004G-C03|Account friction|Prioritize product|Defer cloud|Local-first|Continue provider evaluation|No provisioning|Mac uptime dependency|Approved|
|PO Decision D4 PO-004H-01|Responsive UI ready|Evaluate mobile before intelligence|Begin local mobile validation|Bound foundation risk|Skip to Phase 2|Validate existing flows|Device help required|Approved|
|Architect Recommendation D5|Phone testing|Protect private data|Temporary synthetic profiles|Repeatable isolated tests|Live profile|No provider operations|No real coverage proof|Adopted|
|Engineering Decision D6|No prior manifest or worker|Bound mobile experiment|Demo-only manifest, existing mark, standalone preference, no service worker|Avoid storing athlete data|Persistent offline cache|No new browser storage|No cold offline launch|Implemented|
|Technical Constraint / Open Question D7|Physical evidence missing|Keep private access|Require trusted TLS and exact authorized phone for Wi-Fi|Loopback belongs to each device|Local browser only|Phone checks tracked separately|Trust installation and OS restrictions|Open until verified|
|User Requirement / Product Owner Decision PO-004H-02|Cellular use predominates over local Wi-Fi|Prioritize core development|Defer phone access, private HTTPS and PWA installation|Local network access does not cover the intended use|Continue temporary HTTPS or private networking|Mac Local-first remains primary, cloud deferred|Physical usability and remote access unverified|Approved|
|Architect Recommendation|Temporary root review accepted within local scope|Minimize residual access|End the session and remove security artifacts|No further phone test required|Keep the listener available|Retain reusable engineering only|Future device work requires renewed approval|Implemented|

## 2026-12-25 · Phase boundary and CB-002-000 V1

PO rows are User Requirement / Product Owner Decision, approved. AR rows are Architect Recommendation, adopted within 000 engineering scope without separate PO endorsement. ED rows are Engineering Decision implemented for review. TC is Technical Constraint, active. OQ is Open Question, unresolved.

|ID|Trigger and current problem|User need|Decision and rationale|Alternative|Impact and trade-off|Dependency|
|---|---|---|---|---|---|---|
|PO-004H-03|Closure, phone untested|Local continuity|Accept Phase 1 conditionally on Mac within tested scope|Wait for mobile|Close phase with deferred access|004H evidence|
|PO-004H-04|Accepted work on feature branch|Stable foundation|Merge reviewed #6 into develop for traceability|Leave branch isolated|Shared baseline, main unchanged|178f64e CI and tree check|
|PO-002-01|Future analyses overlap|Predictable sequence|Approve eight stages to order prerequisites|Single analytics release|Separate reviews take time|Master checklist|
|PO-002-02|Risk of unsupported inference|Reliable inputs|Start 000 only to establish evidence first|Start feature work|Postpone visible additions|a8bd5aa|
|AR-000-1|Units vary by source|Comparable measurements|Centralize definitions to scope conversion|Per-screen formulas|Shared compatibility burden|Metric version|
|AR-000-2|Missing inputs|Free repeatable results|Deterministic skills before AI for reproducibility|AI fallback|Less interpretation|Local snapshot|
|AR-000-3|Uneven history|Use safe subsets|Per-capability gates isolate shortages|Global score|More rules to audit|14 ceilings|
|AR-000-4|Missing inputs resemble zero|Honest totals|Explicit null reasons preserve observations|Impute|Partial totals|Quality states|
|AR-000-5|Methods change|Reproduce findings|Version evidence and fixtures to identify drift|Unversioned notes|Review overhead|Method ledger|
|AR-000-6|Existing skills and UI|Preserve behavior|Extend registry and reducers to avoid divergence|New router|Legacy constraints|Skill contracts|
|ED-000-1|Mixed endpoint fallback|Verifiable arithmetic|Limit analysis to ledger-linked list revisions for provenance|Merge summaries|Narrower sport and metric scope|v7 parser 1|
|ED-000-2|No new UI required|Protect owner data|Internal read-only analysis in existing Engine to avoid writes|New endpoint or materialization|Scan cost, no migration|Active local Scope|
|TC-000-1|Discarded labels and partial scans|Avoid false completeness|Retain ambiguity and separate scans from enrichment|Reconstruct units|Less coverage|Existing stored evidence|
|OQ-000-1|001 needs comparable clocks|Reliable period totals|Pending choice of independent references and acceptable tolerances|Remain list-only|Broader assessment waits|Architect protocol and PO scope|

## CB-002-001 V1 · Running-first

The owner approved PO-002-03 (000 conditional pass), PO-002-04 (merge #7 after checks), PO-002-05 (001 road scope), PO-002-06 (Mac sole sync owner), PO-002-07 (existing Mac DB read-only, no provider calls) and PO-002-08 (retain RV-154–157 and earlier limitations). PR #7 merged at 4381098 after four green checks on 973c4e4. Sport priorities follow ROADMAP.

Engineering chose Monday weeks, inclusive display dates by start instant, an optional exact ID inside the requested period and positive paired observations for pace. These avoid fixed-duration DST windows and mismatched totals. Equal clock intervals flag possible duplicates without collapsing IDs. Fuzzy matching could conflate distinct events. Unit evidence uses existing v7 JSON, leaving legacy rows intact. New evidence can cause a new current revision on replay. No migration or readiness promotion.
