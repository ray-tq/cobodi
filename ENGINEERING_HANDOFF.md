# CB-001-004G V1 — Technical Closure Review

Updated 2026-12-24 16:47 UTC · feature/CB-001-004G-v1 → develop · [PR #5](https://github.com/ray-tq/cobodi/pull/5) OPEN · implementation f092174 · reviewed baseline 37565d7. Use git rev-parse HEAD and [PR checks](https://github.com/ray-tq/cobodi/pull/5/checks) for current revision.

**Current decision supersedes checkpoint 4.** The Product Owner deferred provider selection and cloud deployment. Keep Mac local runtime and Auto Sync as the sole active path. No provider selection, signup, billing review, deployment, migration or OAuth action pending. Preserve private read-only preview and all readiness limitations.

- [Gate matrix and regression](docs/PROJECT_STATUS.md) · [Master Checklist](docs/COBODI_Project_Checklist.md) · [RV-138–143](docs/REVIEW_FINDINGS.md). Local regression 153/153 and isolated smoke passed. Hosted macOS capacity affected baseline CI.
- Documentation and normalized manifest only. No runtime, workflow, secret, schema or migration change. Existing evidence, runbook and feasibility assessment retained. Recheck publication and export before push.
- Seek final Architect Review and separate PO approval before merging. Proposed next checkpoint is [004H local mobile validation planning](docs/ROADMAP.md). Do not start 004H or Phase 2.

## Historical 004G preparation · superseded by deferral

Branch feature/CB-001-004G-v1 from develop. [PR #4](https://github.com/ray-tq/cobodi/pull/4) head 0d4ba07d3d3a42732001911e4675485a9fe347d7 merged at 41c4e4f386888b8204fa0e48ab8abe6f38014968 after three successful checks, identical tree. 004F CONDITIONAL PASS · Mobile-first Personal Alpha. Earlier handoff in Git. No changes to main. [Master checklist](docs/COBODI_Project_Checklist.md) separates Architect verification from reported results. Read newest entry first. Use git log -1 for current SHA and git show --stat for files. No schema change. Only synthetic validation. No provisioning, private transfer, OAuth changes, paid services, merge, 004H or Phase 2.

### Checkpoint 0 · 2026-12-24 09:52 UTC · parent 41c4e4f

PO-004F-05/06/07 recorded. Merge and tree verified, local read-only aggregate baseline unchanged, integrity OK. No live calls. Next evaluate free hosting. Carry forward all data limitations.

[PR #5](https://github.com/ray-tq/cobodi/pull/5) targets develop. [Research and constraints](docs/CLOUD.md).

### Checkpoint 1 · 2026-12-24 09:53 UTC · parent dd6f876

Official pricing, threat model, sizing estimates, migration options and provider constraints reviewed in docs/CLOUD.md. Zero-cost entitlement and private OAuth blocked on confirmation. Next implement isolated security tests.

### Checkpoint 2 · 2026-12-24 09:54 UTC · parent dd99ad6

Private read-only mode and Linux vault implemented. Five POSIX synthetic tests passed on Mac for authentication, expiry, cross-owner rejection, vault recovery, tampering and sync fence. Hosted Linux results tracked in PR. No real HTTPS or Linux service claim. Next validate release and backup.

### Checkpoint 3 · 2026-12-24 09:58 UTC · parent 6a9ea28

Release unit generator, operations command and verified backup prepared. Seven Mac POSIX tests passed, including loopback Uvicorn. Restore/restart also preserved a full synthetic 48-read ledger. Build, TypeScript and eight browser widths passed. See docs/PRIVATE_RUNBOOK.md. ARM64 service and off-host disaster recovery untested. Next review authorization gates.

## Review entry point

[Deployment decision and A–G gates](docs/CLOUD.md) · [Release, recovery and limitations](docs/PRIVATE_RUNBOOK.md) · [CI](https://github.com/ray-tq/cobodi/pull/5/checks). Implementation f092174. New files backend/private_access.py, scripts/private_runtime.py and tests/test_private.py. Existing local mode and seven-tool policy retained. Private service cannot synchronize. No actual activation evidence. Index and normalized export checked before each push. Hosted checks are commit-specific, never infer success from a prior revision.

### Checkpoint 4 · 2026-12-24 10:00 UTC · parent f092174

CB-001-004G V1 — Deployment Authorization Gate. Mac 153/153 including 7 POSIX security and recovery cases. Build, TypeScript and browser smoke passed. ARM64 CI added. Keep Mac as sole owner. Await explicit decisions on eligibility, provider, billing, access, OAuth and transfer. No deployment or merge.
