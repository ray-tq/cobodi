# Local architecture
Next static export → FastAPI loopback → SQLite v7. Store applies migrations. Sync prioritizes recent reads above bounded history. OAuth uses state and PKCE, Windows DPAPI stores provider secrets separately. Typed ingestion validates provider fields. Projection groups UTC timestamps by IANA zone, excludes duplicate candidates and computes sport-specific coverage. Synthetic fixtures replace the transport for verification. Protection uses SQLite online backup, authenticated encryption and a same-account transactional restore. See [backup guide](BACKUP.md).

## 004E read path

Runtime user_version is 7. Historical v6 appears in restore tests only. docs/schema.sql and verify.py check the separate design schema. No new schema migration. Existing v7 JSON extension columns carry validated source fields and split metadata. Workout edits use an owner preference namespace keyed by source, scoped identity and activity ID. Settings writes preserve it. Scope is rechecked before edits. read_clock invalidates the shared projection. Values never enter provider operations. Backups include persisted settings. Device tokens stay in a separate DPAPI or macOS Keychain-backed vault.

Read [metrics](METRICS.md), [analytics](ANALYTICS.md), [sync](SYNC_REVIEW.md) and [readiness](READINESS.md) before extending the model.
