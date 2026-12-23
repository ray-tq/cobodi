BEGIN IMMEDIATE;
CREATE TABLE subjects(id TEXT PRIMARY KEY CHECK(length(trim(id))>0)) STRICT;
CREATE TABLE imports(
 owner TEXT NOT NULL REFERENCES subjects(id),
 digest TEXT NOT NULL CHECK(length(digest)=64),
 source TEXT NOT NULL CHECK(source IN ('csv','fit')),
 available_at INTEGER NOT NULL CHECK(available_at>=0),
 raw BLOB NOT NULL CHECK(length(raw)>0),
 PRIMARY KEY(owner, digest, source)
) STRICT;
CREATE TABLE sessions(
 owner TEXT NOT NULL, digest TEXT NOT NULL, source TEXT NOT NULL,
 external_id TEXT NOT NULL CHECK(length(trim(external_id))>0),
 sport TEXT NOT NULL CHECK(length(trim(sport))>0),
 observed_at INTEGER NOT NULL CHECK(observed_at>=0),
 duration_s REAL NOT NULL CHECK(duration_s>0 AND duration_s<1e308),
 distance_m REAL CHECK(distance_m>=0 AND distance_m<1e308),
 PRIMARY KEY(owner,source,external_id),
 FOREIGN KEY(owner,digest,source) REFERENCES imports(owner,digest,source)
) STRICT;
CREATE INDEX sessions_history ON sessions(owner,observed_at DESC);
CREATE INDEX imports_cutoff ON imports(owner,available_at);
PRAGMA user_version=1;
COMMIT;
