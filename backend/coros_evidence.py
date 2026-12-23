"""Keep only protocol facts, never activity payloads, tokens or provider IDs."""
import hashlib
import json
import re
from datetime import date


def parse_activity(result):
    """Return only a schema classification. Unknown or empty formats do not verify reads."""
    def structured(value):
        if isinstance(value, list):
            return bool(value) and structured(value[0])
        if not isinstance(value, dict):
            return False
        if any(structured(value[k]) for k in ("records","activities","data","items","list") if k in value):
            return True
        return (isinstance(value.get("sportType"), (str,int)) and
                any(value.get(k) for k in ("startTimestamp","startTime","date","labelId")))

    if structured(result.get("structuredContent")):
        return "structured"
    for block in result.get("content",[]):
        if not isinstance(block,dict) or block.get("type") != "text":
            continue
        text = block.get("text")
        if not isinstance(text,str):
            continue
        try:
            decoded = json.loads(text)
            if structured(decoded):
                return "json"
            if isinstance(decoded,str):
                text = decoded
        except ValueError:
            pass
        m = re.search(r"(?m)^\s*1[.)]\s+[^\n]+?(\d{4}-\d{2}-\d{2})",text)
        if m and re.search(r"(?i)\b(?:duration|distance|sporttype|labelid)\s*[:=]\s*\d",text):
            try:
                date.fromisoformat(m[1])
                return "text"
            except ValueError:
                pass
    return None


def describe(item):
    name = item["name"]
    if not re.fullmatch(r"[a-zA-Z0-9_.-]{1,128}",name):
        raise ValueError("invalid tool name")
    schema = item.get("inputSchema",{})
    return name, {"schema_sha256":hashlib.sha256(json.dumps(schema,sort_keys=True).encode()).hexdigest(),
                  "read_only_hint":item.get("annotations",{}).get("readOnlyHint") is True,
                  "limit_parameter":"limit" in schema.get("properties",{})}
