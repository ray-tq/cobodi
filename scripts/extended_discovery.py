"""One approved 003B batch, outside web app. Persist structural evidence only."""
import base64
import io
import json
import os
from pathlib import Path
import re
import sys
import time
from datetime import date, timedelta

import fitdecode
import httpx

from backend.coros import Connection, TOOL, AUTH_SCOPE, RESOURCE, Failure, existing_client
from scripts.discover_history import Probe

NAMES = """queryActivitySummary queryActivityDetail queryActivityLapData
queryCustomActivityLapData queryHeartRateTimeSeries downloadActivityFitFiles
queryActivityFitFileDownloadUrls queryEvoLab queryPersonalRecords queryDailyHealthData
querySleepOverview querySleepStages querySleepHrv queryStressTimeSeries
queryHealthCheckTimeSeries queryTrainingSchedule queryScheduledWorkoutDetails
queryTrainingPlanLibrary queryTrainingPlanDetails queryWorkoutLibrary
queryWorkoutDetails queryRoutes""".split()
KEYS = """lapGroups laps lapIndex distance time totalLength avgPace avgSpeedV2 avgPower
avgHr maxHr avgCadence avgStrideLength elevGain totalDescent labelId sportType
startTimestamp endTimestamp workoutId planId idInPlan duration pace speed heartRate
elevation power cadence stroke swolf weight reps repetitions sets exercise sleep
hrv stress recovery trainingLoad restingHeartRate date days data items records
routeId cursor nextCursor stages workouts plans routes startTime endTime""".split()
WORDS = """distance duration pace speed heart rate elevation ascent descent power cadence
stride lap stroke swolf weight reps repetitions sets exercise rest sleep hrv stress
recovery load records routes workouts plan stages timestamp calories""".split()
UNITS = "km/h m/s /100m /100yd /km /mi bpm rpm spm ms km kg lb min sec W m s".split()
MAX = 16*1024*1024


def unpack(result):
    blocks = result.get("content",[])
    text = "\n".join(b["text"] for b in blocks if b.get("type")=="text")
    data = result.get("structuredContent")
    try:
        parsed = json.loads(text)
        if isinstance(parsed,str):
            text = parsed
        elif isinstance(parsed,(dict,list)):
            data = parsed
    except ValueError:
        pass
    return text,data


def ident(text,key):
    m = re.search(r'(?i)\b'+key+r'["\s:=\x60*]+([0-9]{1,32})(?![\w.-])',text)
    return m[1] if m else ""


def planning_diagnostic(payload,key):
    """Offline only. Distinguish a legacy numeric-regex miss from absent data."""
    if key not in {"idInPlan","planId","workoutId"}:
        raise ValueError("unknown key")
    if isinstance(payload,str):
        try:
            payload=json.loads(payload)
        except ValueError:
            return "unsupported_structure"
    if not isinstance(payload,list) or not all(isinstance(row,dict) for row in payload):
        return "unsupported_structure"
    if not payload:
        return "empty_library"
    values=[row.get(key) for row in payload]
    if not any(v is not None and v!="" for v in values):
        return "missing_identifier"
    if not all(isinstance(v,(str,int)) and not isinstance(v,bool) for v in values):
        return "unsupported_structure"
    return "numeric_supported" if ident(json.dumps(payload),key) else "legacy_parser_defect"


def activities(text):
    found = {}
    for block in re.split(r"(?m)^\s*\d+[.)]\s+",text)[1:]:
        code,ref = ident(block,"sportType"),ident(block,"labelId")
        if not ref or not code:
            continue
        args = dict(labelId=ref,sportType=int(code))
        start,end = (int(ident(block,k) or 0) for k in ("startTimestamp","endTimestamp"))
        segment = None
        if 10**9<=start<end<10**10:
            segment = dict(args,startTimestamp=start,endTimestamp=min(end,start+300))
        found.setdefault(code,(args,segment))
    return found


def structure(result):
    text,data = unpack(result)
    clean = re.sub(r'https?://\S+|[A-Za-z0-9+/=_-]{128,}'," ",text)
    fields = set()
    def walk(item):
        if isinstance(item,dict):
            for key,value in item.items():
                if key in KEYS:
                    fields.add(key+"."+type(value).__name__)
                walk(value)
        elif isinstance(item,list):
            for part in item[:16]:
                walk(part)
    walk(data)
    return dict(shape=type(data).__name__ if data is not None else "text" if text else "other",
        fields=sorted(fields),words=[w for w in WORDS if re.search(r"(?i)\b"+w+r"\b",clean)],
        units=[u for u in UNITS if re.search(r"(?i)\d\s*"+re.escape(u)+r"(?![\w/])",clean)],
        link=bool(re.search("https?://",text)),empty=bool(data in ([],{}) or re.search(
            r"(?i)\b(?:no (?:matching |available )?(?:data|records|plans|routes|workouts|results|activities|sleep)|not found|0 records)\b",clean)))


def inspect_fit(result):
    candidates = []
    for b in result.get("content",[]):
        candidates.extend([b.get("data"),b.get("resource",{}).get("blob"),b.get("text")])
    for value in candidates:
        if not isinstance(value,str):
            continue
        for chunk in re.findall(r"[A-Za-z0-9+/]{80,}={0,2}",value):
            if len(chunk)>14_000_000:
                return "oversize"
            try:
                raw = base64.b64decode(chunk,validate=True)
                if raw[8:12]!=b".FIT" or len(raw)>10*1024*1024:
                    continue
                fields = set()
                with fitdecode.FitReader(io.BytesIO(raw),check_crc=fitdecode.CrcCheck.RAISE) as reader:
                    for frame in reader:
                        if isinstance(frame,fitdecode.FitDataMessage) and frame.name=="record":
                            for f in frame.fields:
                                if f.name in ("timestamp","heart_rate","speed","enhanced_speed","distance",
                                        "power","cadence","altitude","enhanced_altitude") and f.value is not None:
                                    fields.add(f.name+"."+type(f.value).__name__+"."+
                                               (f.units if f.units in UNITS else "?"))
                return sorted(fields) or "valid_no_selected_record_fields"
            except Exception:
                return "invalid_or_unsupported"
    return "no_inline_fit_recognized"


class Limited(httpx.SyncByteStream):
    def __init__(self,stream):
        self.inner = stream

    def __iter__(self):
        size = 0
        for chunk in self.inner:
            size += len(chunk)
            if size>MAX:
                raise Failure("response_limit")
            yield chunk

    def close(self):
        self.inner.close()


class Batch(Probe):
    def __init__(self,client,folder):
        super().__init__(client,folder)
        self.path = folder/"extended-003B.json"
        self.used = set()
        self.begin = time.monotonic()
        self.expected = None

    def save(self,state):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(state=state,events=self.events,
            elapsed_ms=round((time.monotonic()-self.begin)*1000))),encoding="utf8")
        # Some Windows scanners briefly lock the previous evidence file.
        for attempt in range(4):
            try:
                os.replace(tmp,self.path)
                break
            except PermissionError:
                if attempt==3:
                    raise
                time.sleep(.05)

    def before(self,request):
        obj = json.loads(request.content)
        method = obj["method"]
        if str(request.url)!=RESOURCE or request.method!="POST" or len(self.events)>=26:
            raise Failure("boundary")
        request.headers["Accept-Encoding"]="identity"
        if method=="tools/call":
            args = obj["params"]
            name = args["name"]
            if (args!=self.expected or name not in [TOOL,*NAMES] or name in self.used
                    or (name in NAMES[5:7] and args["arguments"].get("limit")!=1)):
                raise Failure("denied")
            self.used.add(name)
        elif method in ("initialize","notifications/initialized","tools/list") and method not in self.used:
            name = method
            self.used.add(method)
        else:
            raise Failure("unexpected")
        self.events.append(dict(method=name,status="pending"))
        self.save("running")
        self.started = time.monotonic()

    def after(self,response):
        response.stream = Limited(response.stream)
        self.response = response
        self.events[-1].update(http=response.status_code,status="http")
        if response.headers.get("content-encoding","identity")!="identity" or response.is_redirect:
            raise Failure("boundary")
        super().after(response)
        self.events[-1]["status"]="received"

    def _invoke(self,send,name,arguments):
        matrix = (Path(__file__).resolve().parents[1]/"docs/COROS_CAPABILITY_MATRIX.md").read_text(encoding="utf8")
        for n in [TOOL,*NAMES]:
            info = self.discovery["tools"][n]
            if not info["read_only_hint"] or "|"+n+"|"+info["schema_sha256"][:12]+"|" not in matrix:
                raise Failure("schema_changed")
        def call(n,args,kind=None):
            if args is None:
                self.events.append(dict(method=n,status="missing_dependency"))
                self.save("running")
                return ""
            self.expected = dict(name=n,arguments=args)
            time.sleep(.5)
            result = send("tools/call",self.expected,10+len(self.events))
            self.finish()
            event = self.events[-1]
            if kind:
                event["sample"]=kind
            if result.get("isError"):
                event["status"]="tool_error"
                self.save("running")
                return ""
            event.update(structure(result))
            event["status"]="empty_hint" if event["empty"] else "response"
            if n==NAMES[5]:
                event["fit"]=inspect_fit(result)
            self.save("running")
            text,data = unpack(result)
            return text+"\n"+json.dumps(data)
        today = date.today()
        day = (today-timedelta(days=1)).strftime("%Y%m%d")
        d = dict(startDate=day,endDate=day)
        index = call(TOOL,dict(startDate=(today-timedelta(days=27)).strftime("%Y%m%d"),
                               endDate=today.strftime("%Y%m%d"),limit=20))
        found = activities(index)
        for i,code in [(0,"100"),(1,"402"),(2,"300"),(3,"102"),(5,"100"),(6,"100")]:
            if code not in found:
                code = next((k for k in ("100","102","300","402") if k in found),None)
            args,segment = found.get(code,(None,None))
            if i==3:
                args = segment
            elif args and i==2:
                args = dict(args,lapKind="all")
            elif args and i in (5,6):
                args = dict(args,limit=1)
            call(NAMES[i],args,code)
        for i,args in [(4,d),(7,dict(section="trainingLoad",days=7)),(8,dict(sport="run")),
                       (9,dict(d,metrics="heartRate")),(10,dict(days=1)),(11,dict(days=1)),
                       (12,dict(days=1)),(13,d),(14,d)]:
            call(NAMES[i],args)
        for i,key,extra,query in [(15,"idInPlan",dict(date=day),d),
                                  (17,"planId",dict(startDay=day,endDay=day),{}),
                                  (19,"workoutId",{}, {})]:
            ref = ident(call(NAMES[i],query),key)
            call(NAMES[i+1],{key:ref,**extra} if ref else None)
        call(NAMES[21],{})
        return dict(content=[dict(type="text",text=index)])


if __name__=="__main__":
    raise SystemExit("003B approval consumed. Offline fixtures only.")
