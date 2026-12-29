# Open findings for 004E
Incomplete history, ambiguous duration units, sparse HR and power, four verified sport codes and lap validation limited to paired road groups. Direct Push remains blocked. See RV-097 below. Python 3.13 is unverified. Single-user, single-process local runtime, no network hosting. Restore requires matching connection identities. No automatic transfer of OAuth sessions or migration between devices. No license selected.

Portable archive viewing is separate from live restore. Isolated Keychain round trip passed on owner ARM64. Live Mac OAuth passed. Unattended backup scheduling and physical cross-host transfer remain unverified. Linux supports offline validation only. Do not assume both Mac architectures have passed. CI does not authorize provider access.


## RV-097 and RV-107 · partial live evidence

RV-097 concerns the overhead of repeating the MCP initialization handshake. RV-107 addresses that cost by reusing a session for multiple reads within a sync operation. Separate jobs or history windows can still initialize new sessions. Synthetic coverage cannot establish provider latency or session expiry behavior. See [session review](SYNC_REVIEW.md) for measured reuse. Expiry and new-event timing remain pending. Keep the read allowlist and avoid replaying committed work.

## Closure review

- Mac activation passed. The registration helper expects the historical request scope and explicit response types, while the runtime accepts the approved authorization scope and defaults missing response types to code. Review this difference separately. Never repeat registration to clear a pending state.
- Recent reads do not establish historical completeness. The parser marks stored details and laps partial by design. Verify field coverage and source units separately. Automatic polls were observed. Natural renewal after expiry and sustained polling remain pending. Ownership was checked against the local active connection without querying a provider profile.
- Windows was not modified or independently retested. Separate device vaults and databases do not guarantee independent provider quotas or concurrent session support. Avoid overlapping polls, honor backoff and keep scheduled and on-demand tools in their existing roles. No automatic database merge or unrestricted history scan.
- CI debt: GitHub reported that pinned checkout, setup-node and setup-python actions target deprecated Node.js 20 and run under Node.js 24. Review pinned action upgrades separately. This concerns the Actions runtime, independent of the application Node baseline.


## Personal Alpha boundaries

See [findings](REVIEW_FINDINGS.md) and [readiness gates](READINESS.md). Explicit numeric step labels, unknown sport mappings, complete historical coverage, official results and cross-device concurrency remain unverified. Source summary values are rounded by the provider. Typed observations and selected lap metadata are retained locally, not a full arbitrary raw payload archive. Settings and workout edits share v7 preferences. Use the compact UI flag for presentation rollback. Before reverting server code use a matching pre-edit snapshot because older strict settings readers do not recognize annotation metadata.

## 004F
Independent 004E review reported 133/136 with three missing-fitdecode errors and no assertion failures. Earlier 138/138 used full dependencies. Collection and execution totals differ. No definitive cause for the two-test count difference. Current target Python 3.11 with requirements.txt including fitdecode 0.11.0, Node 24 and npm ci. Local-only vault and network limitations block future cloud use.

RV-140 limits layer-level conclusions. Persisted Summary, partial Detail and partial Lap can coexist with verified fields. Missing units, unverified semantics and unavailable sensors are not reasons to replay identical responses. Persistent scanning requires the local process, an authorized connection and spare budget. No guarantee of new activity latency, absolute account boundary or multi-day fairness. Wider history requires further bounded date selections. Browser simulation cannot verify physical safe areas, touch ergonomics or assistive technology. No change to existing rollback requirement for old preferences.

Revision 02 distinguishes paired road time and distance from legacy layer flags. Full Detail is still unverified. Empty windows and observation counters apply prospectively. No new historical progress while waiting for budget. See [revision review](004F_R02.md).

## 004F R03 · [review boundary](004F_R03.md)

Synthetic acceptance leaves live throughput, fairness, ETA and field completeness unresolved. Demo health, target, coaching and workout examples are presentation fixtures. Device review and optional visual polish remain.

## 004G

004F limitations remain. Live throughput and account-wide quota unknown. No authorization for an external runtime or private data transfer.

Private mode has no active scheduler, provider transport or application writes. No account selection, cloud ARM64 execution, systemd integration, live TLS validation or off-host recovery yet. See [runbook](PRIVATE_RUNBOOK.md).

## 004G Technical Closure Review

Local access and Auto Sync require the Mac backend running and awake. No remote availability or independent sync is established. Oracle and Google Cloud eligibility, pricing, capacity, private OAuth, off-host recovery and Mac-off operation are deferred. No active cloud owner. Reassess only if hosting is reopened. A real phone cannot directly use the Mac loopback address. See [device feasibility](ROADMAP.md). Existing analytical limitations and RV-140–143 remain unchanged.

## 004H

Demo mode is ephemeral, read-only and Mac-dependent. Do not enter personal data. Browser touch and desktop TLS checks cannot certify a phone. In-page connection detection uses online events, visibility changes and a ten-second health check with a four-second timeout. Loss can remain undetected between checks. An unavailable Mac cannot serve a fresh page. No offline store, background sync or automatic data migration. See [mobile validation](MOBILE_VALIDATION.md).

PO-004H-02 defers physical iPhone and Android access, HTTPS and PWA installation. No inference about cellular reachability, native gestures, Home Screen persistence or installed upgrades. Cloud and RV-138–143 remain deferred or limited as previously recorded. Temporary file cleanup after abnormal process exit needs explicit verification (RV-154). The preview is retired for this review.

## CB-002-000 · observed-only analytics

Internal skills cover one active local connection, one mapped sport, at most 367 inclusive days, and current list revisions only. Whole-connection scan cost remains. No completeness guarantee, sync freshness SLA, device calibration, inference, imported-data parity or scientific validation. A persistence age filter measures local write age only. See [RV-155–157](REVIEW_FINDINGS.md). Physical access, installation and hosting remain deferred.

## CB-002-001 V1 · Running-first

RV-154–157 remain open. An absent recognized label describes parser evidence only. Duplicate detection misses shifted clocks. Observed totals can include multiple IDs per event. Mac comparison pending. No additional capabilities enabled.
