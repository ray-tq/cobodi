CREATE TABLE display_settings(
 owner TEXT PRIMARY KEY REFERENCES subjects(id) ON DELETE CASCADE,
 zone TEXT NOT NULL, auto INTEGER NOT NULL DEFAULT 1 CHECK(auto IN(0,1))
) STRICT;
CREATE TABLE field_diagnostics(
 owner TEXT, connection_id TEXT, request_id TEXT, field TEXT, reason TEXT NOT NULL,
 PRIMARY KEY(owner,connection_id,request_id,field),
 FOREIGN KEY(owner,connection_id,request_id) REFERENCES request_ledger(owner,connection_id,request_id) ON DELETE CASCADE
) STRICT;
PRAGMA user_version=7;
