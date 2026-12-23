"""Single-use local discovery. No HTTP endpoint or caller-selected arguments."""
from collections import Counter
from datetime import date, timedelta
import json
import os
from backend.platform_store import profile, vault_name
from pathlib import Path
import re
import sys
import time

from backend.coros import (ActivityReader, Connection, TOOL, ALLOWED_TOOLS, AUTH_SCOPE,
                           Failure, existing_client, protect)


def windows(today):
    yield {}
    for offset, span, limit in [(0,28,5),(0,28,20),(0,1,5),
                                 *((d,14,5) for d in (90,180,365,730,1095)),(3650,1,5)]:
        end = today - timedelta(days=offset)
        yield dict(startDate=(end-timedelta(days=span-1)).strftime("%Y%m%d"),
                   endDate=end.strftime("%Y%m%d"), limit=limit)


def parse(result):
    body = "\n".join(b["text"] for b in result.get("content",[]) if b.get("type")=="text")
    try:
        decoded = json.loads(body)
        if isinstance(decoded,str):
            body = decoded
    except ValueError:
        pass
    rows = []
    for part in re.split(r"(?m)^\s*\d+[.)]\s+",body)[1:]:
        day = re.search(r"\d{4}-\d\d-\d\d",part.splitlines()[0])
        if not day:
            continue
        def field(key):
            match = re.search(r'(?i)\b'+key+r'["\s:=\x60*]+([0-9]+)',part)
            return match[1] if match else ""
        rows.append((day[0],field("labelId"),field("sportType") or "unknown"))
    keys = [k for k in ("labelId","sportType","startTimestamp","endTimestamp","duration",
            "distance","average pace","average speed","cursor","nextPage") if k.lower() in body.lower()]
    return rows,keys,bool(re.search(r"(?i)\b(?:no (?:matching |sport )?(?:activities|records)|0 records)\b",body))


class Probe(ActivityReader):
    def __init__(self,client,folder):
        super().__init__(client,folder)
        self.events = []
        self.private = {}
        self.schemas = {}

    def _describe(self,item):
        name,info = super()._describe(item)
        schema = item["inputSchema"]
        verbs = "query get retrieve fetch list read download upload update create save schedule submit delete modify".split()
        desc = item.get("description","").lower()
        self.schemas[name] = dict(inputs={k:v.get("type","?") for k,v in schema.get("properties",{}).items()},
            required=schema.get("required",[]),output=bool(item.get("outputSchema")),
            verbs=[v for v in verbs if re.search(r"\b"+v+r"\b",desc)])
        return name,info

    def before(self, request):
        obj = json.loads(request.content)
        method = obj["method"]
        if len(self.events)>=16 or method not in {"initialize","notifications/initialized","tools/list","tools/call"}:
            raise Failure("budget")
        if method=="tools/call":
            params = obj["params"]
            if (params["name"] != "querySportRecords" or params["arguments"] not in list(windows(self.today))
                    or sum(e["method"]==method for e in self.events)>=10):
                raise Failure("denied")
        self.started = time.monotonic()
        self.events.append({"method":method})

    def after(self,response):
        # COROS uses bounded JSON or a single RPC event. Leave SSE streaming to the transport.
        if not response.headers.get("content-type","").startswith("text/event-stream"):
            response.read()
        self.response = response
        self.events[-1]["http"] = response.status_code
        self.finish()

    def finish(self):
        self.events[-1].update(ms=round(1000*(time.monotonic()-self.started)),
                               bytes=self.response.num_bytes_downloaded)

    def _invoke(self,send,name,arguments):
        if name!=TOOL or ALLOWED_TOOLS!=frozenset({"querySportRecords"}) or not self.discovery["complete"]:
            raise Failure("denied")
        if self.discovery["tools"][TOOL]["schema_sha256"][:12]!="2b53706a4ca0":
            raise Failure("schema_changed")
        seen = {}
        for i,args in enumerate(windows(self.today)):
            self._audit(name,"started")
            try:
                result = send("tools/call",dict(name=name,arguments=args),12+i)
                self.finish()
                if result.get("isError"):
                    raise Failure("tool_error")
                rows,fields,empty = parse(result)
                ids = [key for _,key,_ in rows if key]
                days = [day for day,_,_ in rows]
                self.events[-1].update(fields=fields,shape="rows" if rows else "empty" if empty else "unknown",
                    descending=days==sorted(days,reverse=True) if len(set(days))>1 else None,
                    within=all(args["startDate"]<=d.replace("-","")<=args["endDate"] for d in days) if days and args else None,
                    duplicate=len(set(ids))!=len(ids) if ids else None)
                self.private[str(i)] = [len(rows),len(ids),len(set(ids)&seen.keys())]
                seen.update({key:(day,sport) for day,key,sport in rows if key})
                if i==0:
                    first = result
            except Exception:
                self._audit(name,"failed")
                raise
            self._audit(name,"success")
            time.sleep(.55)
        if seen:
            dates = sorted(day for day,_ in seen.values())
            self.private.update(first=dates[0],last=dates[-1],unique=len(seen),
                                sports=dict(Counter(s for _,s in seen.values())))
        return first


def main():
    folder = profile()
    conn = Connection(folder)
    existing_client(conn.client_id)
    status = conn.status()
    if status["state"]!="connected" or set(status["granted"])!=set(AUTH_SCOPE.split()):
        raise Failure("consent")
    probe = Probe(conn.http,folder)
    probe.today = date.today()
    conn.http.event_hooks = {"request":[probe.before],"response":[probe.after]}
    path = folder/"discovery-003A.json"
    path.touch(exist_ok=False)
    outcome = "incomplete"
    try:
        probe.read_one(conn.vault.read()["access"])
        outcome = "complete"
    except Exception as exc:
        outcome = type(exc).__name__
    finally:
        path.write_text(json.dumps(dict(outcome=outcome,events=probe.events,inventory=probe.discovery,
                                        schemas=probe.schemas)),encoding="utf8")
        (folder/("discovery-003A."+vault_name().split(".")[-1])).write_bytes(protect(json.dumps(probe.private).encode()))
        print(outcome,len(probe.events))


if __name__=="__main__" and sys.argv[1:]==["--bounded-003A"]:
    main()
