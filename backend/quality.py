"""Field-specific evidence. No scoring, imputation or cross-sport conversions."""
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
