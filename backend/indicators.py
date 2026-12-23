"""COROS dated load, running PR and provider-day slots. No training prescriptions."""
from datetime import date, datetime, timedelta, timezone
import re
from .coros import Failure


def assessment(text):
    days=re.split(r"(?m)^\s*(\d{4}-\d\d-\d\d)\s*$",text)
    rows=[]
    for day,body in zip(days[1::2],days[2::2]):
        row={"source_day":date.fromisoformat(day).isoformat()}
        for label,key in [("Short-Term Load","short_load"),("Long-Term Load","long_load"),("Load Ratio","load_ratio")]:
            v=re.search(r"(?im)^\s*"+label+r":\s*(\d+(?:\.\d+)?)\s*$",body)
            row[key]=float(v[1]) if v else None
        if any(row[k] is not None for k in ("short_load","long_load","load_ratio")):
            rows.append(row)
    if not rows:
        raise Failure("load_shape")
    return rows


def personal(text):
    for line in text.splitlines():
        m=re.fullmatch(r"(?i)\s*((\d+(?:\.\d+)?)\s*(km|mi|m)|half marathon|marathon):\s*((?:\d+:)?\d+:\d\d) \((\d{4}-\d\d-\d\d), activity \d+\)\s*",line)
        if m:
            unit=(m[3] or m[1]).lower()
            distance=(float(m[2])*{"km":1000,"mi":1609.344,"m":1}[unit] if m[2]
                      else {"half marathon":21097.5,"marathon":42195}[unit])
            yield distance,unit,m[4],date.fromisoformat(m[5]).isoformat()


def hourly(text,day):
    head=re.match(r'^Heart rate (\d{4}-\d\d-\d\d) \(UTC([+-])(\d{1,2}):(\d\d)\), 1-minute samples,',text)
    if not head or day.isoformat()!=head[1] or int(head[4])>=60:
        raise Failure("daily_header")
    off=(int(head[3])*60+int(head[4]))*(1 if head[2]=="+" else -1)
    if abs(off)>840:
        raise Failure("daily_offset")
    tz=timezone(timedelta(minutes=off))
    slots=[]
    for line in text.splitlines()[1:]:
        if not line.strip():
            continue
        match=re.fullmatch(r"(\d{1,2}):00\s+(.+)",line.strip())
        if not match or len(match[2].split())!=60:
            raise Failure("daily_row")
        for minute,token in enumerate(match[2].split()):
            for part in token.split("/"):
                val=re.fullmatch(r"(-|\d+)(?:\+(\d+))?",part)
                if not val:
                    raise Failure("daily_sample")
                dt=datetime(day.year,day.month,day.day,int(match[1]),minute,int(val[2] or 0),tzinfo=tz)
                slots.append(dict(source_day=head[1],utc_offset_min=off,at_s=int(dt.timestamp()),
                                  source_value=None if val[1]=="-" else int(val[1])))
    if not slots:
        raise Failure("daily_empty")
    return slots
