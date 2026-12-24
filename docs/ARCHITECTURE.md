# Local architecture
Next static export → FastAPI loopback → SQLite v7. Store applies migrations. Sync prioritizes recent reads above bounded history. OAuth uses state and PKCE, Windows DPAPI stores provider secrets separately. Typed ingestion validates provider fields. Projection groups UTC timestamps by IANA zone, excludes duplicate candidates and computes sport-specific coverage. Synthetic fixtures replace the transport for verification. Protection uses SQLite online backup, authenticated encryption and a same-account transactional restore. See [backup guide](BACKUP.md).

## 004E read path

Runtime user_version is 7. Historical v6 appears in restore tests only. docs/schema.sql and verify.py check the separate design schema. No new schema migration. Existing v7 JSON extension columns carry validated source fields and split metadata. Workout edits use an owner preference namespace keyed by source, scoped identity and activity ID. Settings writes preserve it. Scope is rechecked before edits. read_clock invalidates the shared projection. Values never enter provider operations. Backups include persisted settings. Device tokens stay in a separate DPAPI or macOS Keychain-backed vault.

Read [metrics](METRICS.md), [analytics](ANALYTICS.md), [sync](SYNC_REVIEW.md) and [readiness](READINESS.md) before extending the model.

## 004G · Deployment prerequisites only

RV-138 and RV-139 block any deployment. Evaluate Oracle Cloud Always Free availability, region, persistent volume, egress, terms and eligibility against alternatives and continued local use. No resource or free quota is assumed. Define a cost ceiling, alerting, shutdown and exit plan before provisioning. Confirm provider permission and approved HTTPS redirect architecture before designing a separate callback. Preserve local trusted hosts and CSRF controls.

Require Linux secret storage with scoped access and rotation, application authentication and session expiry, per-user authorization for every resource and job, private HTTPS, isolated persistent storage, data minimization, retention and deletion, encrypted restore drills, single-owner fenced sync workers, deployment health checks and tested rollback. Treat backups and diagnostics as sensitive. No cloud identity or multi-tenant support exists in this release.

## 004H · PWA prerequisites only

After the security design, review HTTPS, manifest, installability, app icons, standalone launch and route restoration. Plan a versioned service worker for approved static assets only with invalidation, upgrade recovery and offline unavailable states. Keep health data, accounts, callbacks and API responses out of persistent caches. Specify authentication renewal, logout cleanup and device loss handling. Test install, updates, safe areas, accessibility and network transitions on real devices. Native framework undecided.

## 004G · preview boundary

[Threat model, access, cost, provider and ownership design](CLOUD.md). Private read-only service must never inherit local scheduler or OAuth transport. Owner-bound database with one application session. Local mode remains independent.
