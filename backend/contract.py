"""Endpoint-specific evidence. Missing or contradictory units stay unresolved."""
import math
import re
from .coros import Failure


def numeric(value):
    if isinstance(value,str) and re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,9})?",value):
        value=float(value)
    if value is not None and (type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<1e12):
        raise Failure("invalid_data")
    return value


def clock(value):
    if not re.fullmatch(r"(?:\d{1,6}:)?\d{1,6}:[0-5]\d(?:\.\d{1,6})?",value):
        raise Failure("invalid_data")
    parts=value.split(":")
    if len(parts)==3 and (len(parts[1])!=2 or int(parts[1])>=60):
        raise Failure("invalid_data")
    return sum(float(n)*60**i for i,n in enumerate(reversed(parts)))


def summary(text,sport):
    extra={}
    for name,label,unit in [('calories','Calories','kcal'),('load','Training Load',''),
                            ('aerobic','Aerobic TE',''),('anaerobic','Anaerobic TE','')]:
        m=re.search(r'(?im)^\s*'+label+r':\s*(\d+(?:\.\d+)?)\s*'+unit+r'[ \t]*$',text)
        if m:
            extra[name]=numeric(m[1])
    if sport in (100,102):
        for name,label in [('adjusted','Adjusted Pace'),('moving_pace','Moving Average Pace')]:
            m=re.search(r'(?im)^\s*'+label+r':\s*(\d+:[0-5]\d)\s*/km\s*$',text)
            if m and clock(m[1])>0:
                extra[name]=clock(m[1])
    return extra


def flatten(items,depth=0):
    if depth>8 or not isinstance(items,list):
        raise Failure("invalid_data")
    for item in items:
        if isinstance(item,list):
            yield from flatten(item,depth+1)
        elif isinstance(item,dict) and 'laps' in item:
            if item.get('isTotal') is not True and item.get('type') not in ('total','summary'):
                yield from flatten(item['laps'],depth+1)
        else:
            yield item


def running_contract(groups,sport,meters,pace):
    # Only the paired road-run structure with independent summary and cumulative checks.
    if sport!=100 or not meters or not pace or len(groups)!=2 or not all(isinstance(g,dict) for g in groups):
        return False
    if [g.get('type') for g in groups]!=[2,-1]:
        return False
    rows=list(flatten(groups[0].get('laps')))
    totals=list(flatten(groups[1].get('laps')))
    if not rows or len(totals)!=1:
        return False
    distance=duration=0
    for row in rows+totals:
        if not isinstance(row,dict) or any(k in row for k in ('timeUnit','distanceUnit','paceUnit')):
            return False
        d,t=numeric(row.get('distance')),numeric(row.get('time'))
        if d is None or not t:
            return False
        if row is totals[0]:
            return (abs(distance-d)<=1 and abs(duration-t)<=.05 and abs(d/100-meters)<=5.01
                    and d>0 and abs(t*100000/d-pace)<=1 and abs((numeric(row.get('avgPace')) or 0)-pace)<=1)
        duration+=t
        distance+=d
        if abs((numeric(row.get('totalLength')) or 0)-duration)>.05:
            return False
    return False


def step(lap,verified):
    explicit=str(lap.get('stepType',lap.get('type',''))).lower().replace('_','').replace(' ','')
    if explicit in ('warmup','run','work','rest','recovery','cooldown'):
        return explicit
    # Mode codes are retained for audit, never inferred from speed or interval length.
    return 'lap'
