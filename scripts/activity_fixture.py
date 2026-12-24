"""Synthetic data exclusively for the disposable browser test server."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
import time
from backend.readmodel import ZONE
from backend.ingest import Ingest, LIST, SUMMARY, DETAIL, LAP, LOAD, PR


class Fixture:
    def read(self):
        return dict(connection_id="simulation",verified=True,expires=time.time()+3600,granted=["mcp.tools"])


def reply(value):
    return lambda *_: {"content":[dict(type="text",text=value)]} if isinstance(value,str) else {"structuredContent":value}


def add(app,i,code):
    with closing(app.state.sync.store.connect()) as db:
        repo=Ingest(db,"local","simulation")
        dt=datetime.now(ZONE).replace(hour=7,minute=0)-timedelta(days=i)
        stamp=int(dt.timestamp())
        label=str(500+i)
        dist={100:8,102:12,300:1.2,402:None,999:None}[code]
        meters=f"Distance: {dist} km | " if dist else ""
        pace={100:"Average Pace: 5:30 /km",102:"Average Pace: 7:00 /km"}.get(code,"")
        seconds={100:2640,102:5040,300:2400}.get(code,1800)
        aid=repo.fetch(reply(f"1. Synthetic {dt.date()}\n{meters}Duration: {seconds//3600}:{seconds//60%60:02}:00\n{pace}\nlabelId: {label} sportType: {code} startTimestamp: {stamp} endTimestamp: {stamp+seconds}"),LIST,"sync")[0]
        if code==999:
            return
        repo.fetch(reply(f"Average Heart Rate: 136 bpm | Elevation Gain: {310 if code==102 else 12} m"),SUMMARY,"sync",aid)
        repo.fetch(reply("Seconds 0–7 (bpm): 142 141 140 0 138 135 133 132"),DETAIL,"enrich",aid)
        repo.fetch(reply(dict(labelId=label,sportType=code,lapGroups=[dict(laps=[
            dict(lapIndex=j,time=seconds/4,avgHr=130+j) for j in range(1,5)])])),LAP,"enrich",aid)


        if i==0:
            app.state.fixture_enrichment_end=time.time_ns()//1000000


def seed(app):
    s=app.state.sync
    app.state.demo_profiles=examples()
    s.stop.set()
    s.wake.set()
    s.conn.http.close()
    s.conn.vault=Fixture()
    s.bind()
    for i,code in enumerate([100,102,402,300,999]+[100]*8,1):
        add(app,i,code)
    with closing(s.store.connect()) as db:
        repo=Ingest(db,"local","simulation")
        repo.fetch(reply(f"Training Load Assessment\n{datetime.now(ZONE).date()}\nShort-Term Load: 41\nLong-Term Load: 40\nLoad Ratio: 1.025"),LOAD,"scheduled")
        repo.fetch(reply("Running Personal Records\n5 km: 25:00 (2024-01-01, activity 999)"),PR,"scheduled")
    @app.get("/fixture-insert")
    def insert():
        add(app,0,100)
        return {"ok":True}
    app.router.routes.insert(0,app.router.routes.pop())

    @app.get("/fixture-calendar")
    def import_calendar():
        from foundation.imports import FileAdapter
        with closing(s.store.connect()) as db:
            stamp=datetime.now(ZONE).astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            text=f"external_id,sport,start_utc,duration_s,distance_m\npreview,ride,{stamp},1800,8000\n"
            FileAdapter(db,'local').ingest(text.encode(),'csv',int(time.time()))
        return {"ok":True}
    app.router.routes.insert(0,app.router.routes.pop())


def timing(app):
    with closing(app.state.sync.store.connect()) as db:
        values=db.execute("""SELECT persisted_ms-detected_ms,?-persisted_ms,
         read_timing.analytics_ms-persisted_ms,read_timing.rendered_ms-persisted_ms FROM activities JOIN read_timing
         USING(owner,connection_id,activity_id,revision) WHERE label_id='500'""",(app.state.fixture_enrichment_end,)).fetchone()
        assert values and values[-1] is not None,values
        print("Synthetic ms: detect to store, store to enriched / calculated / render ack",values)


def examples():
    """Presentation fixtures for the disposable app only, never persisted."""
    day=datetime.now(ZONE).date().isoformat()
    goal=dict(name="HCMC Marathon",meters=42195,date="2027-01-17",seconds=14400,basis="elapsed",sub=True)
    estimate=dict(meters=42195,seconds=15300,basis="elapsed",source="Nguồn mô phỏng",asOf=day,kind="fitness")
    return dict(A=dict(
        source="Giả lập",asOf=day,
        health=dict(recovery=82,status="Phục hồi tốt",sleep=27000,quality="Tốt",hrv=58,rest=52),
        fitness=dict(vo2=48,level=72,threshold=320,hr=165,trend="Ổn định"),
        goal=dict(goal,prediction=estimate),
        workout=dict(kind="planned",sport="road",name="Chạy nhẹ",objective="Sức bền cơ bản",
                     seconds=2400,meters=6000,pace=400,heart="125–140",
                     structure="10 phút khởi động · 25 phút chạy nhẹ · 5 phút thả lỏng",
                     note="Thông số minh họa, không dùng làm chỉ định tập luyện.")),
        B=dict(goal=goal))
