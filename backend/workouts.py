"""Local user annotations live in a private namespace of the existing v7 preferences."""
import json
from hashlib import sha256
from fastapi import HTTPException
from foundation.typed import now

RUN_TYPES={'easy','recovery','long','tempo','interval','hill'}
RACE_TYPES={'race','simulation'}
ALLOWED=RUN_TYPES|RACE_TYPES|{'other',None}


def identity(row,key):
    scope=key if row['source']=='COROS' else ('local',row['source'])
    return sha256(json.dumps([scope,row['id']]).encode()).hexdigest()


def annotations(db):
    row=db.execute("SELECT json_extract(config,'$.workouts') FROM preferences WHERE owner='local'").fetchone()
    return json.loads(row[0]) if row and row[0] else {}


def classify(db,row,key,value):
    sport=row['sport']
    if value not in ALLOWED or (value in RUN_TYPES and sport not in ('road','trail')) or (
        value in RACE_TYPES and sport not in ('road','trail','cycling','swim','walking','hiking','trekking')):
        raise HTTPException(422,'type')
    data=annotations(db)
    edits=data.setdefault(identity(row,key),[])
    if (edits[-1]['value'] if edits else None)!=value:
        edits.append(dict(value=value,at=now(),source='user'))
        db.execute("""INSERT INTO preferences(owner,config) VALUES('local',json_object('workouts',json(?)))
                   ON CONFLICT(owner) DO UPDATE SET config=json_set(config,'$.workouts',json(?))""",
                   (json.dumps(data),)*2)
        db.execute("UPDATE read_clock SET seq=seq+1")
    return {'workout_type':value}


def context(a):
    intent=a.get('workout_type')
    distance=a.get('meters')
    basis='activity'
    seconds=a.get('seconds')
    pace=a.get('pace')
    if intent in RACE_TYPES:
        basis='elapsed'
        seconds=a.get('elapsed')
        pace=seconds*1000/distance if seconds and distance else None
    elif intent not in ('tempo','interval','hill') and a.get('moving'):
        basis='moving'
        seconds=a['moving']
        pace=a.get('moving_pace') or (seconds*1000/distance if distance else None)
    return dict(basis=basis,seconds=seconds,pace=pace if a['sport'] in ('road','trail') else None)
