import unittest
from datetime import date
from unittest.mock import Mock
import json

from scripts.discover_history import windows, parse, Probe, Failure


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.probe = Probe(None, __import__("pathlib").Path("."))
        self.probe.today = date(2024, 3, 1)

    def call(self, name="querySportRecords", args=None):
        request = Mock(content=json.dumps(dict(method="tools/call", params=dict(
            name=name, arguments=args or {}))).encode())
        self.probe.before(request)

    def test_limits(self):
        samples = list(windows(self.probe.today))
        self.assertEqual(len(samples), 10)
        for args in samples:
            self.call(args=args)
        with self.assertRaises(Failure):
            self.call()
        self.assertNotIn("startDate",str(self.probe.events))

    def test_denied(self):
        with self.assertRaises(Failure):
            self.call("queryActivityDetail")
        with self.assertRaises(Failure):
            self.call(args={"limit":500})
        self.assertFalse(self.probe.events)

    def test_budget(self):
        self.probe.events = [{}]*16
        with self.assertRaises(Failure):
            self.call()

    def test_text(self):
        rows,keys,empty = parse({"content":[{"type":"text","text":
            "1. Synthetic 2000-01-01\nlabelId: 001 sportType: 999 Distance: 1 km"}]})
        self.assertEqual(rows,[("2000-01-01","001","999")])
        self.assertNotIn("001",str(keys))
        self.assertFalse(empty)

    def test_empty_unknown(self):
        self.assertTrue(parse({"content":[{"type":"text","text":"No records"}]})[2])
        self.assertFalse(parse({"content":[]})[2])

    def test_schema_change(self):
        self.probe.discovery = {"complete":True,"tools":{"querySportRecords":{"schema_sha256":"changed"}}}
        send = Mock()
        with self.assertRaises(Failure):
            self.probe._invoke(send,"querySportRecords",{})
        send.assert_not_called()
