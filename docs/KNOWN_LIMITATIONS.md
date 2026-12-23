# Open findings for 004E
Incomplete history, ambiguous duration units, sparse HR and power, four verified sport codes and lap parser changes pending live verification. Direct Push remains blocked. See RV-097 below. Python 3.13 is unverified. Single-user, single-process local runtime, no network hosting. Restore requires matching connection identities. No automatic transfer of OAuth sessions or migration between devices. No license selected.

Portable archive viewing is separate from live restore. Isolated Keychain round trip passed on owner ARM64. Live Mac OAuth, unattended backup scheduling and physical cross-host transfer remain unverified. Linux supports offline validation only. Do not assume both Mac architectures have passed. CI does not authorize provider access.


## RV-097 and RV-107 · live evidence pending

RV-097 concerns the overhead of repeating the MCP initialization handshake. RV-107 addresses that cost by reusing a session for multiple reads within a sync operation. Separate jobs or history windows can still initialize new sessions. Synthetic coverage cannot establish provider latency or session expiry behavior. Retain live E2E verification in 004E after approval. Measure handshake counts and timing across reads, jobs and expiry without recording payloads or tokens. Keep the read allowlist and avoid replaying committed work.
