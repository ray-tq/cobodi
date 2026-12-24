# Open findings for 004E
Incomplete history, ambiguous duration units, sparse HR and power, four verified sport codes and lap parser changes pending live verification. Direct Push remains blocked. See RV-097 below. Python 3.13 is unverified. Single-user, single-process local runtime, no network hosting. Restore requires matching connection identities. No automatic transfer of OAuth sessions or migration between devices. No license selected.

Portable archive viewing is separate from live restore. Isolated Keychain round trip passed on owner ARM64. Live Mac OAuth passed. Unattended backup scheduling and physical cross-host transfer remain unverified. Linux supports offline validation only. Do not assume both Mac architectures have passed. CI does not authorize provider access.


## RV-097 and RV-107 · live evidence pending

RV-097 concerns the overhead of repeating the MCP initialization handshake. RV-107 addresses that cost by reusing a session for multiple reads within a sync operation. Separate jobs or history windows can still initialize new sessions. Synthetic coverage cannot establish provider latency or session expiry behavior. Retain live E2E verification in 004E after approval. Measure handshake counts and timing across reads, jobs and expiry without recording payloads or tokens. Keep the read allowlist and avoid replaying committed work.

## Closure review

- Mac activation passed. The registration helper expects the historical request scope and explicit response types, while the runtime accepts the approved authorization scope and defaults missing response types to code. Review this difference separately. Never repeat registration to clear a pending state.
- Recent reads do not establish historical completeness. The parser marks stored details and laps partial by design. Verify field coverage and source units separately. Token renewal after expiry and sustained polling were not tested. Ownership was checked against the local active connection without querying a provider profile.
- Windows was not modified or independently retested. Separate device vaults and databases do not guarantee independent provider quotas or concurrent session support. Avoid overlapping polls, honor backoff and keep scheduled and on-demand tools in their existing roles. No automatic database merge or unrestricted history scan.
- CI debt: GitHub reported that pinned checkout, setup-node and setup-python actions target deprecated Node.js 20 and run under Node.js 24. Review pinned action upgrades separately. This concerns the Actions runtime, independent of the application Node baseline.
