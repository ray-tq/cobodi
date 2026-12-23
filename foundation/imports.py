import csv
import io
import sqlite3
from datetime import datetime
from hashlib import sha256
from pathlib import Path

FIELDS = ["external_id", "sport", "start_utc", "duration_s", "distance_m"]


def migrate(db):
    db.execute("PRAGMA foreign_keys=ON")
    if db.execute("PRAGMA foreign_keys").fetchone() != (1,):
        raise RuntimeError("foreign keys required")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version == 0:
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone():
            raise ValueError("new database required")
        db.executescript((Path(__file__).parents[1] / "migrations/001_import.sql").read_text(encoding="utf-8-sig"))
    elif version not in (1, 2, 3, 4, 5, 6, 7):
        raise ValueError("unknown schema")


def parse(data, source):
    if source == "csv":
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")), strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("invalid CSV columns or units")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("invalid CSV width")
            start = datetime.fromisoformat(row["start_utc"])
            if start.tzinfo is None or start.utcoffset().total_seconds() != 0:
                raise ValueError("UTC required")
            yield (row["external_id"], row["sport"], int(start.timestamp()),
                   float(row["duration_s"]), float(row["distance_m"]) if row["distance_m"] else None)
    elif source == "fit":
        import fitdecode
        with fitdecode.FitReader(io.BytesIO(data), check_crc=fitdecode.CrcCheck.RAISE) as fit:
            for frame in fit:
                if isinstance(frame, fitdecode.FitDataMessage) and frame.name == "session":
                    start = int(frame.get_value("start_time").timestamp())
                    sport = frame.get_value("sport")
                    if sport is None:
                        raise ValueError("missing sport")
                    yield (f"{start}/{sport}", str(sport), start, frame.get_value("total_timer_time"),
                           frame.get_value("total_distance", fallback=None))
    else:
        raise ValueError("unsupported source")


class FileAdapter:
    def __init__(self, db: sqlite3.Connection, session_owner: str):
        migrate(db)
        self.db, self.owner = db, session_owner

    def ingest(self, data: bytes, source: str, available_at: int):
        if not 0 < len(data) <= 16 * 1024 * 1024:
            raise ValueError("file size")
        digest = sha256(data).hexdigest()
        with self.db:
            key = (self.owner, digest, source)
            if self.db.execute("SELECT 1 FROM imports WHERE owner=? AND digest=? AND source=?", key).fetchone():
                return 0
            self.db.execute("INSERT INTO imports VALUES(?,?,?,?,?)", (*key, available_at, data))
            count = 0
            for row in parse(data, source):
                if row[-1] is not None and not 0 <= row[-1] < 1e308:
                    raise ValueError("invalid distance")
                self.db.execute("INSERT INTO sessions VALUES(?,?,?,?,?,?,?,?)", (*key, *row))
                count += 1
            if not count:
                raise ValueError("no sessions")
            return count

    def history(self, cutoff: int, limit=-1):
        return self.db.execute("""SELECT external_id,sport,observed_at,duration_s,distance_m,
            available_at,source,digest FROM sessions JOIN imports USING(owner,digest,source)
            WHERE owner=? AND observed_at<=? AND available_at<=? ORDER BY observed_at DESC LIMIT ?""",
            (self.owner, cutoff, cutoff, limit)).fetchall()

