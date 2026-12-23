"""Offline registration regressions. No network transport is created."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
import os
from pathlib import Path
import secrets
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import httpx
from backend.coros import Connection, Failure, ISSUER, REDIRECT, RESOURCE, SCOPE
from scripts import register_coros as dcr


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)/"CoachBODI"
        self.env = patch.dict(os.environ, LOCALAPPDATA=tmp.name)
        self.env.start()
        self.addCleanup(self.env.stop)
        factory = patch.object(dcr.httpx, "Client")
        self.client = factory.start().return_value.__enter__.return_value
        self.addCleanup(factory.stop)
        self.client.get.return_value.json.return_value = {
            "issuer":ISSUER, "resource":RESOURCE, "authorization_servers":[ISSUER],
            "scopes_supported":SCOPE.split(), "registration_endpoint":ISSUER+"/connect/register",
            "code_challenge_methods_supported":["S256"], "token_endpoint_auth_methods_supported":["none"]}
        self.data = {"client_id":"fixture-only", "client_name":"CoachBODI", "scope":SCOPE,
                     "redirect_uris":[REDIRECT],"grant_types":["refresh_token","authorization_code"],
                     "response_types":["code"],"token_endpoint_auth_method":"none"}
        self.client.post.return_value.status_code = 201
        self.client.post.return_value.json.return_value = self.data
        self.output = io.StringIO()
        for redirect in (redirect_stdout,redirect_stderr):
            capture = redirect(self.output)
            capture.__enter__()
            self.addCleanup(capture.__exit__,None,None,None)

    def record(self):
        return json.loads((self.folder/"coros-registration.json").read_text(encoding="utf8"))

    def test_201_extra_scope_preserves_identifier_and_blocks(self):
        self.data["scope"] += " openid"
        self.assertEqual(dcr.register(),1)
        self.assertEqual(self.record(),self.data)
        self.assertEqual((self.folder/"coros-client.pending").read_text(),"fixture-only")
        connection = Connection(self.folder, client=MagicMock())
        with self.assertRaisesRegex(Failure,"registration_pending"):
            connection.begin()
        self.assertIsNone(connection.pending)
        self.client.post.assert_called_once()

    def test_durable_before_validation_crash(self):
        def crash(*args):
            self.assertEqual(self.record(), self.data)
            raise RuntimeError("interrupted")
        with patch.object(dcr,"validate_registration",side_effect=crash):
            with self.assertRaisesRegex(RuntimeError,"interrupted"):
                dcr.register()
        self.assertEqual(self.record(),self.data)
        self.assertFalse((self.folder/"coros-client.txt").exists())

    def test_timeout_never_retries(self):
        self.client.post.side_effect = httpx.ReadTimeout("mock timeout")
        with self.assertRaises(httpx.ReadTimeout):
            dcr.register()
        with self.assertRaises(RuntimeError):
            dcr.register()
        self.client.post.assert_called_once()

    def test_no_secret_logging_or_metadata(self):
        marker = secrets.token_hex(32)
        for key in ("access_token","refresh_token","client_secret","registration_access_token",
                    "registration_client_uri","id_token"):
            self.data[key] = marker
        self.assertEqual(dcr.register(),1)
        self.assertNotIn(marker,self.output.getvalue())
        for p in self.folder.iterdir():
            self.assertNotIn(marker.encode(),p.read_bytes())

    def test_missing_scope_cannot_authorize(self):
        del self.data["scope"]
        self.assertEqual(dcr.register(),1)
        self.assertNotIn("scope",self.record())
        self.assertFalse((self.folder/"coros-client.txt").exists())

    def test_matching_metadata(self):
        self.assertEqual(dcr.register(),0)
        self.assertEqual(self.record(),self.data)
        self.assertTrue((self.folder/"coros-client.txt").is_file())
        self.client.post.assert_called_once()

    def test_replacement_once_preserves_original(self):
        self.folder.mkdir()
        original = self.folder/"coros-registration.attempt"
        original.write_text("prior")
        self.data["scope"] += " openid"
        self.assertEqual(dcr.register(replacement=True),1)
        self.assertEqual(self.record(),self.data)
        self.assertEqual(original.read_text(),"prior")
        with self.assertRaises(RuntimeError):
            dcr.register(replacement=True)
        self.client.post.assert_called_once()

    def test_replacement_timeout(self):
        self.folder.mkdir()
        (self.folder/"coros-registration.attempt").touch()
        self.client.post.side_effect = httpx.ReadTimeout("test")
        with self.assertRaises(httpx.ReadTimeout):
            dcr.register(replacement=True)
        with self.assertRaises(RuntimeError):
            dcr.register(replacement=True)
        self.client.post.assert_called_once()
