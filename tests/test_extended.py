import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts.extended_discovery import (Batch, NAMES, TOOL, Failure, RESOURCE,
    httpx, activities, structure, inspect_fit)


class ExtendedTests(unittest.TestCase):
    def test_batch(self):
        matrix = Path("docs/COROS_CAPABILITY_MATRIX.md").read_text(encoding="utf8")
        hashes = dict(re.findall(r"\|(\w+)\|([0-9a-f]{12})\|",matrix))
        def reply(request):
            obj = json.loads(request.content)
            if obj["method"]=="notifications/initialized":
                return httpx.Response(202)
            if obj["method"]=="initialize":
                data = dict(protocolVersion="2025-06-18",capabilities={"tools":{}})
            elif obj["method"]=="tools/list":
                data = dict(tools=[dict(name=n) for n in [TOOL,*NAMES]])
            else:
                data = dict(content=[dict(type="text",text="1. Synthetic 2000-01-01\nlabelId: 123 sportType: 100 startTimestamp: 1100000000 endTimestamp: 1100001000\nplanId: 123 idInPlan: 123 workoutId: 123")])
            return httpx.Response(200,json=dict(id=obj["id"],jsonrpc="2.0",result=data))
        with tempfile.TemporaryDirectory() as tmp, httpx.Client(transport=httpx.MockTransport(reply)) as client:
            b = Batch(client,Path(tmp))
            b._describe=lambda item:(item["name"],dict(schema_sha256=hashes[item["name"]],read_only_hint=True))
            client.event_hooks={"request":[b.before],"response":[b.after]}
            from unittest.mock import patch
            with patch("scripts.extended_discovery.time.sleep"):
                b.read_one("synthetic")
            self.assertEqual(len(b.used),26)
            self.assertNotIn("1100000000",b.path.read_text())
            for name in ["saveWeight",TOOL]:
                b.expected=dict(name=name,arguments={})
                b.events.clear()
                with self.assertRaises(Failure):
                    b.before(httpx.Request("POST",RESOURCE,json=dict(method="tools/call",params=b.expected)))

    def test_sanitized(self):
        result=dict(content=[dict(type="text",text="https://invalid.example/private 42 bpm")])
        self.assertNotIn("private",str(structure(result)))
        self.assertEqual(structure(result)["units"],["bpm"])
        self.assertEqual(inspect_fit(result),"no_inline_fit_recognized")

    def test_bad_timestamp(self):
        self.assertIsNone(activities("1. Synthetic\nlabelId: 123 sportType: 100")["100"][1])
