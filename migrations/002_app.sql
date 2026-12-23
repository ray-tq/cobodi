BEGIN IMMEDIATE;
CREATE TABLE preferences(
 owner TEXT PRIMARY KEY REFERENCES subjects(id), config TEXT NOT NULL CHECK(json_valid(config))
) STRICT;
CREATE TABLE usage_ledger(
 owner TEXT NOT NULL REFERENCES subjects(id), task_id INTEGER NOT NULL,
 timestamp INTEGER NOT NULL, provider TEXT NOT NULL, model TEXT NOT NULL, feature TEXT NOT NULL,
 input_tokens INTEGER NOT NULL, output_tokens INTEGER NOT NULL, cached_tokens INTEGER,
 estimated_micro_usd INTEGER NOT NULL, reported_micro_usd INTEGER,
 token_source TEXT NOT NULL CHECK(token_source IN ('estimated','reported')),
 status TEXT NOT NULL, error TEXT, PRIMARY KEY(owner,task_id)
) STRICT;
CREATE INDEX usage_day ON usage_ledger(owner,timestamp);
PRAGMA user_version=2;
COMMIT;