"""Public COROS metadata and a no-credential MCP handshake. Never registers a client."""
import json
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError

BASE = "https://mcp.coros.com"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def probe():
    client = build_opener(NoRedirect())
    for path in ["/.well-known/oauth-protected-resource/mcp", "/.well-known/oauth-authorization-server"]:
        with client.open(BASE + path, timeout=10) as response:
            meta = json.load(response)
            print({k: meta[k] for k in ("resource", "issuer", "registration_endpoint",
                  "code_challenge_methods_supported", "authorization_servers") if k in meta})
    body = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "CoachBODI", "version": "0.1"}}}
    req = Request(BASE + "/mcp", json.dumps(body).encode(),
                  {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    try:
        with client.open(req, timeout=10) as response:
            print("initialize HTTP", response.status, "authorization not verified")
    except HTTPError as exc:
        print("initialize HTTP", exc.code, "Bearer challenge",
              exc.headers.get("WWW-Authenticate", "").startswith("Bearer"))
        if exc.code != 401:
            raise


if __name__ == "__main__":
    probe()
