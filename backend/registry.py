"""Canonical sport taxonomy; workout intent never follows from title or pace."""
from zoneinfo import ZoneInfo
import os

ZONE=ZoneInfo(os.getenv("COBODI_TIMEZONE","Asia/Ho_Chi_Minh"))
SPORTS={100:"road",102:"trail",300:"swim",402:"strength"}
TITLES=dict(road="Chạy",trail="Trail",swim="Bơi",strength="Sức mạnh",
            core="Core",cycling="Đạp xe",walking="Đi bộ",hiking="Hiking",
            trekking="Trekking",cardio="Workout",yoga="Yoga",other="Khác")
IMPORTS={k:k for k in TITLES}
IMPORTS.update(sleep="sleep",recovery="recovery")
for kind,names in dict(road=["run","running","road running"],trail=["trail running","trail_running"],
                       swim=["swimming","pool swimming"],strength=["strength_training"],
                       cycling=["bike","ride","biking"],walking=["walk"],hiking=["hike"],trekking=["trek","trekking"],
                       cardio=["workout","general workout"],yoga=["mobility"]).items():
    IMPORTS.update(dict.fromkeys(names,kind))


def group(k):
    return {"core":"strength"}.get(k,k)


def registry():
    return {k:dict(title=v,icon=group(k),analytics=k) for k,v in TITLES.items()}
