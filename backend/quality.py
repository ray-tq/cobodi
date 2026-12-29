"""Field-specific evidence. No scoring, imputation or cross-sport conversions."""
import json
from collections import Counter
from zoneinfo import ZoneInfo
from .registry import TITLES, APPLIES, LAND, RUN

def zone(db,default):
    row=db.execute("SELECT zone FROM display_settings WHERE owner='local'").fetchone()
    return ZoneInfo(row[0]) if row else default


def state(row,field):
    sport=row["sport"]
    applicable=APPLIES[field]
    if sport in ("sleep","recovery"):
        return "not_applicable"
    if applicable and sport=="other":
        return "unknown_applicability"
    if applicable and sport not in applicable:
        return "not_applicable"
    if field=="effort":
        # Adjusted pace is numeric evidence only for the provider's own label.
        return "semantics_unverified" if row.get("adjusted") is not None else "adapter_unsupported"
    if row.get(field) is not None:
        return "verified"
    if row["source"]!="COROS":
        return "adapter_unsupported" if field not in ("meters","seconds","pace") else "missing"
    if field in ("lap_duration","swolf","sets"):
        if row["laps"]=="failed":
            return "parser_rejected"
        if row["laps"]=="pending":
            return "not_enriched"
        if field=="lap_duration" and row.get("known_lap_time") and row["known_lap_time"]==row["has_lap_time"]:
            return "verified"
        if field=="lap_duration" and row.get("known_lap_time"):
            return "partial"
        if field=="lap_duration" and row.get("has_lap_time") or field=="swolf" and row.get("has_swolf"):
            return "unit_unverified"
        return "adapter_unsupported" if field=="sets" else "missing"
    if row["summary"]=="failed" or row["detail"]=="failed":
        return "parser_rejected"
    if row["summary"]=="detected" or row["detail"]=="pending":
        return "not_enriched"
    return "missing"


def report(rows):
    result={}
    for row in rows:
        if row["candidate"]:
            continue
        bucket=result.setdefault(row["sport"],{k:Counter() for k in APPLIES})
        for field,tally in bucket.items():
            tally[state(row,field)]+=1
    for bucket in result.values():
        for tally in bucket.values():
            tally["applicable"]=sum(tally.values())-tally["unknown_applicability"]-tally["not_applicable"]
            tally.setdefault("verified",0)
    return result


def endpoint_report(db,key,rows):
    """Assess current projections without rewriting legacy transport states."""
    counts={layer:{axis:Counter() for axis in ("retrieval","parsing","contract","analytics")}
            for layer in ("detail","laps")}
    if not key:
        return counts
    splits={}
    for aid,g,idx,extension in db.execute("""
        SELECT l.activity_id,l.group_no,l.lap_no,l.extension FROM activity_laps l
        JOIN activities a USING(owner,connection_id,activity_id,revision)
        WHERE l.owner=? AND l.connection_id=? ORDER BY l.activity_id,l.group_no,l.lap_no""",key):
        splits.setdefault(aid,[]).append((g,idx,json.loads(extension or '{}')))
    for row in rows:
        if row["source"]!="COROS":
            continue
        for layer in counts:
            values=counts[layer]
            state=row[layer]
            if state not in ("complete","partial"):
                values["retrieval"]["pending" if state=="pending" else "failed_or_rejected"]+=1
                values["parsing"]["unknown"]+=1
                values["contract"]["unassessed"]+=1
                values["analytics"]["unavailable"]+=1
                continue
            values["retrieval"]["stored"]+=1
            if layer=="detail":
                unmapped=row.get("unparsed_count")
                values["parsing"]["parsed" if unmapped==0 else "unresolved_content"]+=1
                # No verified full-detail schema. Count only the observed recovery series.
                values["contract"]["partial"]+=1
                values["analytics"]["recovery_only" if row.get("valid_recovery") else "unavailable"]+=1
            else:
                items=splits.get(row["id"],[])
                ok=paired_complete(row,items)
                values["parsing"]["omitted" if row.get("omitted_lap") else "parsed" if items else "unknown"]+=1
                values["contract"]["road_paired_complete" if ok else "partial"]+=1
                values["analytics"]["split_time_distance" if ok else "fields_only" if row.get("known_lap_time") else "unavailable"]+=1
    return counts


def paired_complete(row,items):
    if (row["code"]!=100 or row.get("omitted_lap") or len(items)<2
            or not row.get("summary_m") or not row.get("summary_pace")):
        return False
    distance=seconds=0
    for pos,(group,index,item) in enumerate(items):
        total=pos==len(items)-1
        if (item.get("contract")!="road-paired-v1" or group!=int(total)
                or item.get("aggregate") is not total or item.get("uncertain_total")
                or item.get("ordinal")!=(0 if total else pos)
                or item.get("meters") is None or not item.get("seconds")):
            return False
        if total:
            return (distance>0 and abs(distance-item["meters"])<=.010001
                    and abs(seconds-item["seconds"])<=.050001
                    and abs(item["meters"]-row["summary_m"])<=5.01
                    and abs(1000*seconds/distance-row["summary_pace"])<=1)
        distance+=item["meters"]
        seconds+=item["seconds"]
    return False


def normalize(metric, sport, source, value, unit, *, canonical=False, status="verified"):
    """Return (usable value, field state). Never mutate or rescale stored SI."""
    if sport not in metric.sports:
        return None, "not_applicable"
    if not metric.source:
        return None, "adapter_unsupported"
    if source != metric.source:
        return None, "semantics_unverified"
    if status != "verified":
        return None, status
    if value is None:
        return None, "missing"
    if type(value) not in (int, float) or not 0 <= value < 1e12:
        return None, "parser_rejected"
    if metric.id == "count":
        return (1, "verified") if value == 1 else (None, "conflict")
    scale = dict(metric.scales).get(unit) if isinstance(unit, str) else None
    if not scale:
        return None, "unit_unverified"
    result = value if canonical else value * scale
    return (result, "verified") if result < 1e12 else (None, "parser_rejected")


def observation(row, metric, sport, stamp, max_age):
    if row["status"] != "stored":
        return None, "retrieval_failed"
    if row["parser"] != 1 or row["schema_version"] != 3:
        return None, "semantics_unverified"
    if not 0 < row["persisted_ms"] <= stamp or not row["start_s"] <= row["end_s"] <= stamp / 1000:
        return None, "temporal_conflict"
    if max_age is not None and stamp - row["persisted_ms"] > max_age:
        return None, "stale"
    source = f'COROS/{row["method"]}/records-v1'
    if metric.id == "meters":
        units = json.loads(row["units"])
        if not isinstance(units, dict):
            return None, "parser_rejected"
        value, unit = row["distance_m"], units.get("distance_m")
        if value is None and units.get("distance_state") == "missing":
            return None, "missing"
        if value is None and units.get("distance_state") == "unverified":
            return None, "unit_unverified"
        if value is None and unit is None:
            return None, "missing_or_unverified_measure"
    elif metric.id == "elapsed":
        value, unit = row["elapsed_s"], "s"
        if value != row["end_s"] - row["start_s"]:
            return None, "conflict"
    else:
        value, unit = 1, None
    return normalize(metric, sport, source, value, unit, canonical=True)
