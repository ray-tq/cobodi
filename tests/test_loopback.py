"""Synthetic callback only. No COROS code or token."""
import secrets
import unittest
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
from urllib.parse import urlsplit, parse_qs
from http.client import HTTPConnection


class Loopback(unittest.TestCase):
    def test_single_use(self):
        pending = {secrets.token_urlsafe(32)}

        class Callback(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                url = urlsplit(self.path)
                query = parse_qs(url.query)
                states = query.get("state", [])
                valid = (url.path == "/callback" and len(states) == 1
                         and states[0] in pending and query.get("code") == ["synthetic"])
                if valid:
                    pending.remove(states[0])
                self.send_response(200 if valid else 400)
                self.end_headers()

        with HTTPServer(("127.0.0.1", 0), Callback) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                state = next(iter(pending))
                for value, status in [("bad",400), (state,200), (state,400)]:
                    conn = HTTPConnection(*server.server_address, timeout=3)
                    try:
                        conn.request("GET", "/callback?code=synthetic&state=" + value)
                        self.assertEqual(conn.getresponse().status, status)
                    finally:
                        conn.close()
            finally:
                server.shutdown()
                thread.join()
