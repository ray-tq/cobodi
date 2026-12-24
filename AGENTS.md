# COBODI engineering protocol

## Start every session

1. Read [ENGINEERING_HANDOFF.md](ENGINEERING_HANDOFF.md) first. Confirm the approved checkpoint against docs/PROJECT_STATUS.md, docs/BRIEF.md, docs/ROADMAP.md and current owner instructions.
2. Inspect git status -sb, staged and unstaged diffs, branch, HEAD and upstream. Fetch origin when available. Check the PR and its checks for the actual SHA. Preserve local edits and sync only by fast-forward on a clean matching branch. Stop to reconcile divergence without resets or force pushes.
3. Resume the existing approved task. Preserve data, authorization and checkpoints. Do not infer approval for a later phase, provider access or merge.

## Complete every task

1. Follow CONTRIBUTING.md. Update relevant tests and run checks appropriate to the change. Use synthetic fixtures only, no live provider calls in tests. Preserve read-only allowlists and deterministic safety gates.
2. Refresh the canonical handoff and docs/PROJECT_STATUS.md. Update docs/DECISION_LOG.md and docs/KNOWN_LIMITATIONS.md when applicable. Record UTC time, scope, implementation SHA, branch, PR, changes, migration impact, evidence by provenance, risks, decisions and next action. Keep earlier handoffs in Git history.
3. Refresh scripts/phase0.sha256 for reviewed content using export normalization. Retest the export. Review the full working tree, stage only safe files, inspect git diff --cached and run python scripts/public_check.py on that index. Never publish personal data, credentials, databases, private logs, raw provider payloads, operational notes or unreviewed screenshots. Keep licensing pending until the owner decides.
4. Commit safe changes under the project identity, push the approved branch and update the PR with a commit-specific handoff link. Verify remote SHA, working tree and CI for that SHA. Report blocked steps honestly. Leave merging to explicit Product Owner approval.
5. Return only a concise review notification with checkpoint, status, branch, SHA, handoff, PR and CI links, test results, blockers and required decisions.

Maintain [Master Checklist](docs/COBODI_Project_Checklist.md) at every checkpoint, including provenance, outstanding work, evidence, approvals and gates.
