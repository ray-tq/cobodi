"""Field-specific evidence. No scoring, imputation or cross-sport conversions."""
import json
from collections import Counter
from zoneinfo import ZoneInfo
from .registry import TITLES

RUN={"road","trail"}
LAND=RUN|{"walking","hiking","trekking","cycling"}
APPLIES={"effort":RUN,"adjusted":RUN,"moving_pace":RUN,"calories":None,"load":None,"aerobic":None,"anaerobic":None,"seconds":None,"hr":None,"meters":LAND|{"swim"},"pace":RUN,"power":RUN|{"cycling"},
         "gain":LAND,"cadence":RUN,"speed":{"cycling"},"moving":LAND,"elapsed":None,
         "swolf":{"swim"},"sets":{"core","strength"},"lap_duration":LAND|{"swim"}}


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
