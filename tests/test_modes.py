import secrets
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from zipfile import ZipFile

from foundation.models import Gateway, MockProvider, Mode, Model, Reply, Settings, TASKS
from foundation.policy import Snapshot
from foundation.skills import Engine, Review, Intervention, REGISTRY
from scripts.export_project import MANIFEST, ROOT, export


class Modes(unittest.TestCase):
    def setUp(self):
        self.now = 100
        self.snapshot = Snapshot(1, False, False, True, True)
        self.data = Review("marathon", True, "synthetic", 300, frozenset({"ready"}), 300, 1000)
        self.item = Intervention("demo/v1", "marathon_heat", "heat", "synthetic-study", 200,
                                 frozenset({"ready"}), "review-a", "review-b")
        self.settings = Settings()
        self.vault = {}
        cloud = Model("openai", "mock-a", Mode.CLOUD, frozenset({"text"}), 1024, "api_key",
                      max_micro_usd=5)
        self.a = MockProvider(cloud)
        self.b = MockProvider(replace(cloud, name="mock-b", provider="gemini"))
        self.local = MockProvider(Model("ollama", "local", Mode.LOCAL, frozenset({"text"}),
                                    1024, "none", "http://127.0.0.1:11434", resources_ok=True))
        self.gateway = Gateway(lambda: self.settings, {"a":self.a,"b":self.b,"local":self.local},
                               lambda provider: bool(self.vault.get(provider)))
        self.engine = Engine(self.gateway, lambda: self.snapshot, lambda: self.now)

    def enable(self, **changes):
        self.vault.update(openai=secrets.token_hex(), gemini=secrets.token_hex())
        self.settings = replace(Settings(Mode.CLOUD, True, TASKS, TASKS, False, "a",
                                  requests=10, tokens=4096, micro_usd=100), **changes)

    def test_T01_default(self):
        self.assertEqual(self.settings.mode, Mode.FREE)
        self.assertFalse(self.settings.enabled)
        self.assertEqual(self.engine.run("safety").status, "ok")

    def test_T02_free_even_with_keys(self):
        self.enable(mode=Mode.FREE)
        for task in TASKS:
            self.assertEqual(self.engine.run(task, confirmed=True).reason, "AI_DISABLED")
        self.assertFalse(self.a.calls or self.b.calls or self.local.calls)

    def test_T03_disabled(self):
        self.enable(enabled=False)
        for auto in (True, False):
            self.assertEqual(self.engine.run("chat", scheduled=auto, confirmed=True).reason, "AI_DISABLED")
        self.assertFalse(self.a.calls)

    def test_T04_code(self):
        self.assertEqual(self.engine.run("pace", self.data).value, 300)
        self.assertEqual(self.engine.run("pace", Review()).status, "partial")
        self.assertFalse(self.a.calls)

    def test_T05_knowledge(self):
        self.engine.import_reviewed(self.item)
        self.assertEqual(self.engine.run("interventions", self.data).source, self.item.evidence)
        self.assertFalse(self.a.calls)

    def test_T06_select_and_report(self):
        self.enable(routes={"weekly":"b"})
        self.b.reply = Reply("maintain", 20, 10, 2, 3)
        self.assertEqual(self.engine.run("weekly").status, "draft")
        self.assertEqual(self.b.calls, [("weekly",512)])
        self.assertEqual(self.gateway.ledger[0].token_source, "reported")
        self.engine.run("weekly", manual="a")
        self.assertEqual(self.gateway.ledger[1].token_source, "estimated")
        self.assertEqual(len(self.a.calls), 1)

    def test_T07_vision(self):
        self.enable()
        self.assertEqual(self.engine.run("vision").reason, "CAPABILITY")
        self.assertFalse(self.a.calls)

    def test_T08_budget(self):
        for key, value, code in [("tokens",511,"TOKEN_LIMIT"),("micro_usd",4,"COST_LIMIT"),
                                 ("requests",0,"REQUEST_LIMIT")]:
            self.enable(**{key:value})
            self.assertEqual(self.engine.run("chat").reason, code)
        self.assertFalse(self.a.calls)
        self.enable(tokens=512)
        self.engine.run("chat")
        self.assertEqual(self.engine.run("chat").reason, "TOKEN_LIMIT")
        self.now += 86400
        self.assertEqual(self.engine.run("chat").status, "draft")

    def test_T09_paid_fallback(self):
        self.enable(fallback="b", allow_fallback=True)
        self.a.error = RuntimeError()
        self.assertEqual(self.engine.run("daily").reason, "PAID_FALLBACK_DENIED")
        self.assertFalse(self.b.calls)
        self.settings = replace(self.settings, paid_fallback=True)
        self.assertEqual(self.engine.run("daily").status, "draft")

    def test_T10_gate(self):
        self.enable()
        self.a.reply = Reply("increase")
        self.snapshot = replace(self.snapshot, pain=True)
        self.assertEqual(self.engine.run("plan").reason, "PAIN")
        self.a.reply = Reply("bypass")
        self.assertEqual(self.engine.run("plan").reason, "UNKNOWN_ACTION")

    def test_T11_scanner(self):
        self.engine.import_reviewed(self.item)
        self.assertEqual(self.engine.review(self.data, research=True)[1].value, self.item.ref)
        self.assertFalse(self.a.calls)
        self.snapshot = replace(self.snapshot, pain=True)
        self.assertEqual(self.engine.run("scan", self.data).reason, "PAIN")
        self.assertEqual(self.engine.run("scan", replace(self.data, feedback="stop")).status,"blocked")

    def test_T12_gap_and_expiry(self):
        self.assertIsNone(self.engine.run("scan", self.data).value)
        self.assertIn("marathon_heat", self.engine.backlog)
        with self.assertRaises(ValueError):
            self.engine.import_reviewed(replace(self.item, safety_review=""))
        self.engine.import_reviewed(self.item)
        self.engine.run("scan", self.data)
        self.now = 200
        self.assertEqual(self.engine.run("scan", self.data).status,"insufficient_knowledge")
        self.assertEqual(self.engine.run("scan", replace(self.data,weather_source="")).reason,"MISSING_WEATHER")

    def test_T13_no_secrets(self):
        self.enable()
        secret = self.vault["openai"]
        self.a.error = RuntimeError(secret)
        self.engine.run("daily")
        self.assertNotIn(secret, repr((self.gateway.ledger,self.engine.trace)))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in [MANIFEST] + [r.split("  ")[1] for r in (ROOT/MANIFEST).read_text().splitlines()]:
                dest = root/name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes((ROOT/name).read_bytes())
            (root/".env").write_text(secret)
            with ZipFile(export(root)) as archive:
                self.assertFalse(any(secret.encode() in archive.read(n) for n in archive.namelist()))

    def test_T14_local(self):
        self.enable(mode=Mode.LOCAL, default="local", fallback="a", allow_fallback=True, paid_fallback=True)
        self.assertEqual(self.engine.run("chat").status, "draft")
        self.local.error = RuntimeError()
        self.assertEqual(self.engine.run("chat").status, "partial")
        self.assertFalse(self.a.calls)
        with self.assertRaises(ValueError):
            replace(self.local.model, endpoint="https://example.org")

    def test_T15_reload_permissions(self):
        self.enable()
        self.engine.schedule("weekly", 101, "weekly", Review, 7)
        self.assertFalse(self.engine.tick())
        self.settings = replace(self.settings, automatic=frozenset())
        self.now = 101
        self.assertEqual(self.engine.tick()["weekly"].reason,"AUTOMATION_DENIED")
        self.settings = Settings()
        self.now = 108
        self.assertEqual(self.engine.tick()["weekly"].reason,"AI_DISABLED")
        self.assertFalse(self.a.calls)

    def test_revoked_and_quota(self):
        self.enable(confirm=True)
        self.assertEqual(self.engine.run("chat").reason, "CONFIRMATION_REQUIRED")
        self.vault.clear()
        self.assertEqual(self.engine.run("chat", confirmed=True).reason, "CREDENTIAL_REQUIRED")
        self.enable(allow_fallback=True, paid_fallback=True, fallback="b")
        self.a.error = OverflowError()
        for _ in range(2):
            self.assertEqual(self.engine.run("chat").reason, "QUOTA")
        self.assertEqual(len(self.a.calls),1)
        self.assertFalse(self.b.calls)
        self.assertEqual(self.engine.run("pace", self.data).value,300)

    def test_registry_and_priority(self):
        self.assertTrue(all(s.acceptance and s.version and s.modes for s in REGISTRY.values()))
        self.enable()
        self.engine.import_reviewed(self.item)
        self.engine.review(self.data, research=True)
        self.assertFalse(self.a.calls)
        self.engine.review(replace(self.data,goal="unknown"), research=True)
        self.assertEqual(len(self.a.calls),1)
