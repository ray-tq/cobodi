from pathlib import Path
import sqlite3
root = Path(__file__).parent
db = sqlite3.connect(":memory:")
db.executescript((root/"docs/schema.sql").read_text())
assert db.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0] == 38
db.executemany("INSERT INTO users VALUES (?, '2026-01-01')", [('a',), ('b',)])
def add(user, ident, source, available='2026-01-01', payload='{}'):
    db.execute("INSERT INTO activities VALUES (?,?, '2026-01-01', ?, ?, '1', ?)", (user,ident,available,source,payload))
for user in 'ab':
    add(user,'1','fit/1')
for args in [('a','2','fit/1'),('c','1','fit/1'),('a','3','bad','2026-01-01','{')]:
    try:
        add(*args)
    except sqlite3.IntegrityError:
        continue
    raise AssertionError(args)
add('a','4','fit/4','2026-04-01')
assert db.execute("SELECT id FROM activities WHERE user_id='a' AND observed_at<=? AND available_at<=?", ('2026-03-01',)*2).fetchall()==[('1',)]
db.execute("DELETE FROM users WHERE id='a'")
assert db.execute("SELECT user_id FROM activities").fetchall()==[('b',)]
print("PASS: 38 tables, deduplication, FK, JSON, cutoff, scoped deletion")
