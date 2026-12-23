ALTER TABLE activities ADD COLUMN enriched_ms INTEGER;
ALTER TABLE activities ADD COLUMN lap_state TEXT NOT NULL DEFAULT 'pending';
ALTER TABLE activities ADD COLUMN coaching_state TEXT NOT NULL DEFAULT 'pending';
ALTER TABLE activity_details ADD COLUMN recovery_count INTEGER;
ALTER TABLE activity_details ADD COLUMN recovery_end_bpm INTEGER CHECK(recovery_end_bpm BETWEEN 1 AND 300);
ALTER TABLE activity_details ADD COLUMN unparsed_count INTEGER NOT NULL DEFAULT 0;
CREATE TABLE recovery_samples(
 owner TEXT NOT NULL, connection_id TEXT NOT NULL, activity_id TEXT NOT NULL, revision INTEGER NOT NULL,
 offset_s INTEGER NOT NULL CHECK(offset_s BETWEEN 0 AND 3600),
 bpm INTEGER CHECK(bpm BETWEEN 1 AND 300),
 PRIMARY KEY(owner,connection_id,activity_id,revision,offset_s),
 FOREIGN KEY(owner,connection_id,activity_id,revision) REFERENCES activity_details(owner,connection_id,activity_id,revision) ON DELETE CASCADE
) STRICT;
ALTER TABLE sync_jobs ADD COLUMN found INTEGER NOT NULL DEFAULT 0;
ALTER TABLE sync_jobs ADD COLUMN outcome TEXT;
ALTER TABLE sync_jobs ADD COLUMN run_generation INTEGER;
CREATE TABLE sync_control(
 owner TEXT NOT NULL, connection_id TEXT NOT NULL, next_ms INTEGER NOT NULL DEFAULT 0,
 blocked_ms INTEGER NOT NULL DEFAULT 0, failures INTEGER NOT NULL DEFAULT 0,
 foreground_ms INTEGER NOT NULL DEFAULT 0, last_reconcile_ms INTEGER NOT NULL DEFAULT 0,
 expected_ms INTEGER, expected_sport INTEGER, fast_index INTEGER NOT NULL DEFAULT 0,
 idle_count INTEGER NOT NULL DEFAULT 0, last_ok_ms INTEGER, last_error TEXT,
 PRIMARY KEY(owner,connection_id),
 FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE
) STRICT;
PRAGMA user_version=4;
