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
