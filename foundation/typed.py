"""Scoped SQLite v3, separate from the phase-zero reference schema."""
from contextlib import closing
from pathlib import Path
import sqlite3
import time
from uuid import uuid4

DDL = Path(__file__).resolve().parents[1]/"migrations/003_typed.sql"


def check(db):
    if db.execute("PRAGMA integrity_check").fetchall()!=[("ok",)] or db.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("integrity")


def apply(db,script=DDL):
    statement=""
    for ch in script.read_text(encoding="utf8"):
        statement+=ch
        if ch==";" and sqlite3.complete_statement(statement):
            db.execute(statement)
            statement=""
    if statement.strip():
        db.execute(statement)
    check(db)


def upgrade(db):
    if not db.execute("PRAGMA foreign_keys").fetchone()[0]:
        raise ValueError("foreign keys required")
    with db:
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version in (3,4,5,6,7):
            return
        if version!=2:
            raise ValueError("expected v2")
        check(db)
        path = Path(db.execute("PRAGMA database_list").fetchone()[2])
        backup = path.with_name(path.name+".pre003-"+uuid4().hex+".bak")
        with closing(sqlite3.connect(path)) as source, closing(sqlite3.connect(backup)) as copy:
            source.backup(copy)
            check(copy)
            with closing(sqlite3.connect(":memory:")) as trial:
                copy.backup(trial)
                trial.execute("PRAGMA foreign_keys=ON")
                with trial:
                    trial.execute("BEGIN")
                    apply(trial)
        apply(db)
        return backup


def restore_copy(backup,target):
    """Recover to a NEW file only. Never overwrite an open database."""
    with closing(sqlite3.connect(backup.as_uri()+"?mode=ro",uri=True)) as src:
        check(src)
        if src.execute("PRAGMA user_version").fetchone() not in ((2,),(3,),(4,),(5,),(6,)):
            raise ValueError("expected v2, v3, v4, v5 or v6 backup")
        target.touch(exist_ok=False)
        with closing(sqlite3.connect(target)) as dst:
            src.backup(dst)
            check(dst)


def upgrade_sync(db):
    _step(db,3,"004_sync.sql")


def upgrade_quality(db):
    _step(db,6,"007_quality.sql")


def upgrade_history(db):
    _step(db,5,"006_history.sql")


def upgrade_read(db):
    _step(db,4,"005_read.sql")


def _step(db,source_version,name):
    with db:
        db.execute("BEGIN IMMEDIATE")
        version=db.execute("PRAGMA user_version").fetchone()[0]
        if version in range(source_version+1,8):
            return
        if version!=source_version:
            raise ValueError("unexpected source version")
        path=Path(db.execute("PRAGMA database_list").fetchone()[2])
        backup=path.with_name(path.name+".pre"+name[:3]+"-"+uuid4().hex+".bak")
        script=DDL.with_name(name)
        with closing(sqlite3.connect(path)) as source, closing(sqlite3.connect(backup)) as copy:
            source.backup(copy)
            check(copy)
            with closing(sqlite3.connect(":memory:")) as trial:
                copy.backup(trial)
                trial.execute("PRAGMA foreign_keys=ON")
                apply(trial,script)
        apply(db,script)


def now():
    return time.time_ns()//1_000_000


class Scope:
    def __init__(self,db,owner,connection):
        self.db,self.key = db,(owner,connection)
        if not db.execute("PRAGMA foreign_keys").fetchone()[0] or not self.one(
                "SELECT active FROM provider_connections WHERE owner=? AND connection_id=? AND active=1"):
            raise PermissionError("connection")

    @classmethod
    def create(cls,db,owner):
        ident = uuid4().hex
        with db:
            db.execute("INSERT INTO provider_connections(owner,connection_id) VALUES(?,?)",(owner,ident))
        return cls(db,owner,ident)

    def one(self,sql,*args):
        return self.db.execute(sql,(*self.key,*args)).fetchone()

    def remove(self):
        with self.db:
            self.db.execute("DELETE FROM provider_connections WHERE owner=? AND connection_id=?",self.key)

    def enqueue(self,key,priority,trigger):
        with self.db:
            self.db.execute("""INSERT INTO sync_jobs(owner,connection_id,job_id,job_key,priority,trigger_kind,status)
                VALUES(?,?,?,?,?,?,'queued') ON CONFLICT(owner,connection_id,job_key)
                WHERE status IN ('queued','running') DO UPDATE SET priority=min(priority,excluded.priority),
                updated_ms=excluded.updated_ms""",(*self.key,uuid4().hex,key,priority,trigger))
            return self.one("""SELECT job_id FROM sync_jobs WHERE owner=? AND connection_id=?
                AND job_key=? AND status IN ('queued','running')""",key)[0]

    def claim(self,worker,ts,auto=True):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.db.execute("""UPDATE sync_jobs SET status='queued',updated_ms=? WHERE owner=? AND connection_id=?
                AND status='running' AND lease_until_ms<=?""",(ts,*self.key,ts))
            if self.one("SELECT 1 FROM sync_jobs WHERE owner=? AND connection_id=? AND status='running'"):
                return None
            row = self.one("""SELECT job_id,fence FROM sync_jobs WHERE owner=? AND connection_id=?
                AND status='queued' AND next_ms<=? AND (? OR priority<>1) ORDER BY
                    CASE WHEN trigger_kind='selected' THEN 0
                         WHEN trigger_kind='enrich' THEN 2
                         WHEN trigger_kind='history_enrich' AND created_ms<=? THEN 2
                         WHEN trigger_kind='history_enrich' THEN 3
                         ELSE priority END,created_ms,rowid LIMIT 1""",ts,auto,ts-3600000)
            if row:
                self.db.execute("""UPDATE sync_jobs SET status='running',lease_owner=?,lease_until_ms=?,
                    attempts=attempts+1,fence=fence+1,updated_ms=? WHERE owner=? AND connection_id=? AND job_id=?""",
                    (worker,ts+60000,ts,*self.key,row[0]))
                return row[0],row[1]+1

    def finish(self,job,fence,worker,ts,watermark,coverage):
        with self.db:
            if not self.db.execute("""UPDATE sync_jobs SET status='done',updated_ms=? WHERE owner=? AND
                    connection_id=? AND job_id=? AND fence=? AND lease_owner=? AND lease_until_ms>?
                    AND status='running'""",(ts,*self.key,job,fence,worker,ts)).rowcount:
                raise PermissionError("lost lease")
            self.db.execute("""INSERT INTO sync_checkpoints(owner,connection_id,kind,watermark_s,last_success_ms,coverage)
                SELECT owner,connection_id,job_key,?,?,? FROM sync_jobs WHERE owner=? AND connection_id=? AND job_id=?
                ON CONFLICT(owner,connection_id,kind) DO UPDATE SET watermark_s=coalesce(excluded.watermark_s,watermark_s),
                last_success_ms=coalesce(excluded.last_success_ms,last_success_ms),coverage=excluded.coverage,updated_ms=excluded.updated_ms""",
                (watermark if coverage=="verified" else None,ts if coverage=="verified" else None,coverage,*self.key,job))

    def budget(self,bucket,window_ms):
        return self.one("SELECT reserved,consumed,blocked_until_ms FROM quota_ledger WHERE owner=? AND connection_id=? AND bucket=? AND window_ms=?",bucket,window_ms) or (0,0,None)

    def reserve(self,bucket,window_ms,amount,hard_limit,ts):
        if type(amount) is not int or amount<=0:
            raise ValueError("amount")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            reserved,used,blocked = self.budget(bucket,window_ms)
            if (blocked and blocked>ts) or (hard_limit is not None and reserved+used+amount>hard_limit):
                return False
            self.db.execute("""INSERT INTO quota_ledger(owner,connection_id,bucket,window_ms,reserved)
                VALUES(?,?,?,?,?) ON CONFLICT(owner,connection_id,bucket,window_ms) DO UPDATE
                SET reserved=reserved+excluded.reserved,updated_ms=excluded.updated_ms""",(*self.key,bucket,window_ms,amount))
            return True

    def settle(self,bucket,window_ms,amount,blocked_until=None):
        if type(amount) is not int or amount<=0:
            raise ValueError("amount")
        with self.db:
            if not self.db.execute("""UPDATE quota_ledger SET reserved=reserved-?,consumed=consumed+?,
                blocked_until_ms=max(coalesce(blocked_until_ms,0),coalesce(?,0)),updated_ms=?
                WHERE owner=? AND connection_id=? AND bucket=? AND window_ms=? AND reserved>=?""",
                (amount,amount,blocked_until,now(),*self.key,bucket,window_ms,amount)).rowcount:
                raise ValueError("no reservation")
