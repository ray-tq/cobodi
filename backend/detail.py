"""Normalize only known metrics. Diagnostics never include provider text or values."""
import re
from .coros import Failure

SLOTS = re.compile(r"(?i)^\s*seconds\s+(\d+)\s*[-–—]\s*(\d+)\s*\(bpm\):\s*(.+)$")


def detail(data):
    samples, metrics, unknown = {}, [], 0

    def sample(offset, bpm):
        if (type(offset)!=int or not 0<=offset<=3600 or offset in samples or
                bpm is not None and (type(bpm)!=int or not 1<=bpm<=300)):
            raise Failure("recovery_value")
        samples[offset]=bpm

    def visit(item,depth=0):
        nonlocal unknown
        if depth>8:
            raise Failure("detail_depth")
        if isinstance(item,list):
            for part in item:
                visit(part,depth+1)
        elif isinstance(item,dict):
            for key,value in item.items():
                if key in ("data","detail","details","activity","content","text","metrics"):
                    visit(value,depth+1)
                elif key=="recovery" and isinstance(value,list):
                    for point in value:
                        if not isinstance(point,dict) or "bpm" not in point:
                            raise Failure("recovery_shape")
                        sample(point.get("offsetSeconds"),point["bpm"])
                        unknown+=len(set(point)-{"offsetSeconds","bpm"})
                elif key not in ("labelId","sportType"):
                    unknown+=1
        elif isinstance(item,str):
            for line in item.splitlines():
                m=SLOTS.match(line)
                if not m:
                    if line.strip():
                        metrics.append(line)
                        unknown+=1
                    continue
                start,end=map(int,m.groups()[:2])
                values=m[3].split()
                if len(values)!=end-start+1:
                    raise Failure("recovery_span")
                for offset,v in enumerate(values,start):
                    if v not in ("-","null") and not v.isdecimal():
                        raise Failure("recovery_unit")
                    if v=="0":
                        unknown+=1
                    sample(offset,None if v in ("-","null","0") else int(v))
        else:
            unknown+=1
    visit(data)
    return "\n".join(metrics),samples,unknown
