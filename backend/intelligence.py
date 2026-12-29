"""Internal read-only skill binding. Use a trusted active Scope in a read transaction."""
from datetime import datetime
from math import isfinite, fsum
from collections import Counter

from foundation.analytics import AnalyticalResult, Coverage, LIMITED, gate
from foundation.typed import Scope
from . import history, quality
from .readmodel import fingerprint
from .registry import METRICS, SPORTS, ZONE
from .sync import OWNER


class LocalAnalytics:
    def __init__(self, scope: Scope, *, synthetic=False):
        self.db, self.key = scope.db, scope.key
        self.synthetic = synthetic

    def evaluate(self, skill, request, stamp):
        if self.key[0] != OWNER or not self.db.in_transaction:
            raise PermissionError("active local snapshot required")
        Scope(self.db, *self.key)
        spec = skill.analysis
        metric = METRICS[spec.metric]
        first, last, sport = request.first, request.last, request.sport
        if first.year < 2000 or not 0 <= (last-first).days <= 366 or (
                request.max_age_ms is not None and request.max_age_ms < 0):
            raise ValueError("analysis range")
        if request.period != "range":
            expected = type(request).calendar(sport, first, request.period)
            if (first,last) != (expected.first,expected.last):
                raise ValueError("calendar mismatch")
        zone = quality.zone(self.db, ZONE)
        job = history.load(self.db, self.key)
        scanned = tuple((max(a, str(first)), min(b, str(last))) for a, b in job["scanned"]
                        if a <= str(last) and b >= str(first))
        gaps = history.uncovered([(str(first), str(last))], scanned)
        truncated = tuple((a, b) for a, b in job["truncated"] if a <= str(last) and b >= str(first))
        flags = set()
        if sport not in spec.sports:
            flags.add("not_applicable")
        rows = self.db.execute("""
            SELECT v.activity_id,v.revision,v.start_s,v.end_s,v.elapsed_s,v.distance_m,
                   v.units,v.parser,v.schema_version,a.sport,a.persisted_ms,a.enriched_ms,
                   a.summary_state,a.detail_state,a.lap_state,l.method,l.status
            FROM activities a JOIN activity_revisions v USING(owner,connection_id,activity_id,revision)
            JOIN request_ledger l ON (l.owner,l.connection_id,l.request_id)=
                                      (v.owner,v.connection_id,v.request_id)
            WHERE a.owner=? AND a.connection_id=? ORDER BY v.activity_id""", self.key)
        columns = [col[0] for col in rows.description]
        seen, accepted, persisted = set(), {}, []
        enriched = 0
        clocks, exclusions = {}, Counter()
        if zone.key != "Asia/Ho_Chi_Minh":
            flags.add("provider_day_alignment_unverified")
        for record in rows:
            row = dict(zip(columns, record))
            if sport not in SPORTS.values() or SPORTS.get(row["sport"]) != sport:
                continue
            if not first <= datetime.fromtimestamp(row["start_s"], zone).date() <= last:
                continue
            aid = row["activity_id"]
            if aid in seen:
                flags.add("conflict")
                accepted.pop(aid, None)
                continue
            interval = row["start_s"], row["end_s"]
            if interval in clocks and clocks[interval] != aid and request.activity_id in (None, aid, clocks[interval]):
                flags.add("potential_duplicate_ids")
            if request.activity_id == aid or interval not in clocks:
                clocks[interval] = aid
            if request.activity_id is not None and aid != request.activity_id:
                continue
            seen.add(aid)
            persisted.append(row["persisted_ms"])
            enriched += int(row["summary_state"] == "persisted" and
                            row["detail_state"] == row["lap_state"] == "complete")
            def observe(key):
                return quality.observation(row, METRICS[key], sport, stamp, request.max_age_ms)
            if metric.id == "elapsed_pace":
                metres, state = observe("meters")
                seconds, clock_state = observe("elapsed")
                if state == "verified":
                    state = clock_state
                if state == "verified" and (not metres or not seconds):
                    state = "nonpositive_pace_input"
                value = (seconds, metres)
            else:
                value, state = observe(metric.id)
            if state == "verified":
                accepted[aid] = (row["revision"], value)
            else:
                exclusions[state] += 1
                flags.add(state)
        n = len(accepted)
        applicable = len(seen) if sport in spec.sports else 0
        coverage = Coverage((first, last), zone.key, scanned, tuple(map(tuple, gaps)), truncated,
                            len(seen), applicable, n, applicable-n, min(persisted, default=None), enriched,
                            period=request.period, excluded=tuple(sorted(exclusions.items())))
        readiness = gate(spec.capability, n, flags)
        value = None
        if readiness == LIMITED:
            samples = [v for _, v in accepted.values()]
            if metric.id == "elapsed_pace":
                value = 1000 * sum(s for s, _ in samples) / fsum(m for _, m in samples)
            elif metric.id == "meters":
                value = fsum(samples)
            else:
                value = sum(samples)
            if not isfinite(value) or value < 0:
                raise ValueError("invalid result")
        if gaps:
            flags.add("scan_gap" if seen else "not_synchronized")
        if enriched < len(seen):
            flags.add("not_enriched")
        if truncated:
            flags.add("potential_truncation")
        if not n and "not_applicable" not in flags:
            flags.add("insufficient_samples")
        refs = tuple((aid, rev) for aid, (rev, _) in accepted.items())
        subject = fingerprint(self.key)
        reasons = tuple(sorted(flags))
        explanation = (f"Đã tính trên {n} hoạt động hợp lệ trong máy. Phạm vi có thể thiếu."
                       if value is not None else
                       "Cần một bản ghi đúng môn, nguồn, đơn vị và thời gian để tính. "
                       "Kiểm tra phạm vi và các lỗi dữ liệu " + ", ".join(reasons))
        if readiness == "UNSUPPORTED":
            explanation = "Chỉ số chưa áp dụng cho môn này. Chọn môn được hỗ trợ."
        identity = [subject, skill.skill_id, skill.version, str(request), zone.key, stamp, refs, self.synthetic]
        return AnalyticalResult(
            fingerprint(identity), skill.skill_id, skill.version, subject, spec.metric, value,
            metric.unit, stamp, refs, metric.source, metric.version, coverage, reasons, readiness,
            metric.validation, (metric.limitation, "Provider scan dates do not prove display-day completeness", "Distinct IDs, not confirmed events"), reasons,
            explanation, metric.description, metric.formula, "synthetic" if self.synthetic else "COBODI-derived", sport)
