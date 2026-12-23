-- Additive runtime v3. Executed inside BEGIN IMMEDIATE by foundation.typed.
CREATE TABLE provider_connections(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  provider TEXT NOT NULL DEFAULT 'coros' CHECK(provider='coros'), generation INTEGER NOT NULL DEFAULT 1 CHECK(generation>0), active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)), zone TEXT,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id),
  FOREIGN KEY(owner) REFERENCES subjects(id),
  UNIQUE(connection_id)
) STRICT;
CREATE TABLE request_ledger(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  request_id TEXT NOT NULL, method TEXT NOT NULL, status TEXT NOT NULL, http INTEGER, bytes INTEGER CHECK(bytes>=0), latency_ms INTEGER CHECK(latency_ms>=0), priority INTEGER CHECK(priority BETWEEN 0 AND 3), retry_after_ms INTEGER,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,request_id),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE activities(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  activity_id TEXT NOT NULL, label_id TEXT NOT NULL CHECK(length(label_id)>0), sport INTEGER NOT NULL CHECK(sport>=0),
  start_s INTEGER NOT NULL CHECK(start_s>0), end_s INTEGER NOT NULL CHECK(end_s>=start_s), source_day TEXT NOT NULL,
  revision INTEGER NOT NULL CHECK(revision>0), digest TEXT NOT NULL, detected_ms INTEGER NOT NULL, available_ms INTEGER, persisted_ms INTEGER NOT NULL,
  summary_state TEXT DEFAULT 'detected' CHECK(summary_state IN ('detected','persisted','failed')),
  detail_state TEXT DEFAULT 'pending' CHECK(detail_state IN ('pending','complete','partial','failed')),
  analytics_state TEXT DEFAULT 'pending' CHECK(analytics_state IN ('pending','complete','failed')),
  partial INTEGER DEFAULT 1 CHECK(partial IN (0,1)), analytics_ms INTEGER, ui_ms INTEGER,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,activity_id),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  UNIQUE(owner,connection_id,label_id)
) STRICT;
CREATE TABLE activity_revisions(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  activity_id TEXT NOT NULL, revision INTEGER NOT NULL, request_id TEXT NOT NULL, digest TEXT NOT NULL, distance_m REAL CHECK(distance_m>=0), duration_s REAL CHECK(duration_s>=0), elapsed_s INTEGER NOT NULL CHECK(elapsed_s>=0), pace_s_km REAL CHECK(pace_s_km>0), speed_m_s REAL CHECK(speed_m_s>=0), start_s INTEGER NOT NULL,end_s INTEGER NOT NULL, source_day TEXT NOT NULL, parser INTEGER DEFAULT 1, units TEXT NOT NULL CHECK(json_valid(units)),
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,activity_id,revision),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,activity_id) REFERENCES activities(owner,connection_id,activity_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE activity_summaries(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  activity_id TEXT NOT NULL, revision INTEGER NOT NULL, request_id TEXT NOT NULL, distance_m REAL CHECK(distance_m>=0), workout_s REAL CHECK(workout_s>=0), moving_s REAL CHECK(moving_s>=0), pace_s_km REAL CHECK(pace_s_km>0), speed_m_s REAL CHECK(speed_m_s>=0), hr_bpm REAL CHECK(hr_bpm BETWEEN 1 AND 300), cadence_spm REAL CHECK(cadence_spm>=0), power_w REAL CHECK(power_w>=0), gain_m REAL CHECK(gain_m>=0), units TEXT NOT NULL CHECK(json_valid(units)),
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,activity_id,revision),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,activity_id,revision) REFERENCES activity_revisions(owner,connection_id,activity_id,revision) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE activity_details(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  activity_id TEXT NOT NULL, revision INTEGER NOT NULL, request_id TEXT NOT NULL, distance_m REAL CHECK(distance_m>=0), workout_s REAL CHECK(workout_s>=0), moving_s REAL CHECK(moving_s>=0), pace_s_km REAL CHECK(pace_s_km>0), speed_m_s REAL CHECK(speed_m_s>=0), hr_bpm REAL CHECK(hr_bpm BETWEEN 1 AND 300), cadence_spm REAL CHECK(cadence_spm>=0), power_w REAL CHECK(power_w>=0), gain_m REAL CHECK(gain_m>=0), units TEXT NOT NULL CHECK(json_valid(units)),
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,activity_id,revision),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,activity_id,revision) REFERENCES activity_revisions(owner,connection_id,activity_id,revision) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE lap_groups(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  activity_id TEXT NOT NULL, revision INTEGER NOT NULL, group_no INTEGER NOT NULL, request_id TEXT NOT NULL,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,activity_id,revision,group_no),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,activity_id,revision) REFERENCES activity_revisions(owner,connection_id,activity_id,revision) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE activity_laps(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  activity_id TEXT NOT NULL, revision INTEGER NOT NULL, group_no INTEGER NOT NULL, lap_no INTEGER NOT NULL CHECK(lap_no>=0), source_distance REAL CHECK(source_distance>=0), source_time REAL CHECK(source_time>=0), source_hr REAL, source_pace REAL, start_s INTEGER, end_s INTEGER CHECK(end_s>=start_s), extension TEXT CHECK(json_valid(extension)),
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,activity_id,revision,group_no,lap_no),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,activity_id,revision,group_no) REFERENCES lap_groups(owner,connection_id,activity_id,revision,group_no) ON DELETE CASCADE
) STRICT;
CREATE TABLE series(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  request_id TEXT NOT NULL, source_day TEXT NOT NULL, unit TEXT NOT NULL CHECK(unit='bpm'),
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,request_id),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE samples(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  request_id TEXT NOT NULL, at_s INTEGER NOT NULL, hr_bpm INTEGER CHECK(hr_bpm BETWEEN 1 AND 300),
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,request_id,at_s),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES series(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE training_snapshots(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  request_id TEXT NOT NULL, source_day TEXT NOT NULL, load_points REAL NOT NULL CHECK(load_points>=0),
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,request_id,source_day),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE personal_records(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  request_id TEXT NOT NULL, distance_m REAL NOT NULL CHECK(distance_m>0), duration_s REAL NOT NULL CHECK(duration_s>0), sport TEXT DEFAULT 'run',
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,request_id,distance_m),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE quality_findings(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  request_id TEXT NOT NULL, reason TEXT NOT NULL,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,request_id,reason),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE outbox(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  activity_id TEXT NOT NULL, revision INTEGER NOT NULL,kind TEXT NOT NULL, delivered_ms INTEGER,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,activity_id,revision,kind),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE,
  FOREIGN KEY(owner,connection_id,activity_id,revision) REFERENCES activity_revisions(owner,connection_id,activity_id,revision) ON DELETE CASCADE
) STRICT;
CREATE TABLE sync_jobs(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  job_id TEXT NOT NULL, job_key TEXT NOT NULL, priority INTEGER NOT NULL CHECK(priority BETWEEN 0 AND 3), trigger_kind TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('queued','running','done','failed')), lease_owner TEXT, lease_until_ms INTEGER, fence INTEGER NOT NULL DEFAULT 0, attempts INTEGER DEFAULT 0, next_ms INTEGER DEFAULT 0, reason TEXT,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,job_id),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE sync_checkpoints(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  kind TEXT NOT NULL, watermark_s INTEGER, last_success_ms INTEGER, coverage TEXT NOT NULL, next_ms INTEGER,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,kind),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE quota_ledger(
  owner TEXT NOT NULL,
  connection_id TEXT NOT NULL,
  bucket TEXT NOT NULL, window_ms INTEGER NOT NULL, reserved INTEGER DEFAULT 0 CHECK(reserved>=0), consumed INTEGER DEFAULT 0 CHECK(consumed>=0), blocked_until_ms INTEGER,
  schema_version INTEGER NOT NULL DEFAULT 3 CHECK(schema_version=3),
  created_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  updated_ms INTEGER NOT NULL DEFAULT (unixepoch()*1000),
  PRIMARY KEY(owner,connection_id,bucket,window_ms),
  FOREIGN KEY(owner,connection_id) REFERENCES provider_connections(owner,connection_id) ON DELETE CASCADE
) STRICT;
CREATE UNIQUE INDEX active_job ON sync_jobs(owner,connection_id,job_key) WHERE status IN ('queued','running');
CREATE UNIQUE INDEX single_worker ON sync_jobs(owner,connection_id) WHERE status='running';
CREATE INDEX job_due ON sync_jobs(owner,connection_id,status,priority,next_ms);
CREATE INDEX recent_activity ON activities(owner,connection_id,start_s DESC);
CREATE INDEX request_history ON request_ledger(owner,connection_id,created_ms);
PRAGMA user_version=3;
