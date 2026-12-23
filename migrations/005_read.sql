-- Preserve the v3 single load field. Short, long and ratio are distinct.
CREATE TABLE load_assessments(
 owner TEXT NOT NULL, connection_id TEXT NOT NULL, request_id TEXT NOT NULL,
 source_day TEXT NOT NULL, short_load REAL CHECK(short_load>=0),
 long_load REAL CHECK(long_load>=0), load_ratio REAL CHECK(load_ratio>=0),
 PRIMARY KEY(owner,connection_id,request_id,source_day),
 FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
ALTER TABLE personal_records ADD COLUMN achieved_day TEXT;
ALTER TABLE personal_records ADD COLUMN distance_source TEXT;
-- No bpm assumption for provider minute rows without explicit units.
CREATE TABLE daily_hr_slots(
 owner TEXT NOT NULL, connection_id TEXT NOT NULL, request_id TEXT NOT NULL,
 source_day TEXT NOT NULL, utc_offset_min INTEGER NOT NULL CHECK(abs(utc_offset_min)<=840),
 at_s INTEGER NOT NULL, source_value INTEGER CHECK(source_value BETWEEN 1 AND 300),
 unit TEXT CHECK(unit IS NULL OR unit='bpm'),
 PRIMARY KEY(owner,connection_id,request_id,at_s),
 FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
CREATE TABLE read_timing(
 owner TEXT NOT NULL,connection_id TEXT NOT NULL, activity_id TEXT NOT NULL, revision INTEGER NOT NULL,
 analytics_ms INTEGER, rendered_ms INTEGER,
 PRIMARY KEY(owner,connection_id,activity_id,revision),
 FOREIGN KEY(owner,connection_id,activity_id,revision) REFERENCES activity_revisions(owner,connection_id,activity_id,revision) ON DELETE CASCADE
) STRICT;
PRAGMA user_version=5;
