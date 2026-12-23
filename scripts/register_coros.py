"""Explicit operator-only DCR. Never run at startup, during build or during tests."""
import json
import os
from backend.platform_store import profile, vault_name
from pathlib import Path
import sys
import httpx
from backend.coros import REDIRECT, ISSUER, RESOURCE, SCOPE


def register(*, replacement=False):
    folder = profile()
    folder.mkdir(parents=True,exist_ok=True)
    original = folder/"coros-registration.attempt"
    if replacement != original.is_file():
        raise RuntimeError("registration state mismatch")
    marker = folder/("coros-replacement.attempt" if replacement else "coros-registration.attempt")
    if any((folder/name).exists() for name in ("coros-replacement.attempt","coros-client.pending","coros-registration.json","coros-client.txt")):
        raise RuntimeError("client already configured")
    with httpx.Client(trust_env=False,timeout=15,follow_redirects=False) as client:
        resource = client.get("https://mcp.coros.com/.well-known/oauth-protected-resource/mcp").json()
        meta = client.get(ISSUER+"/.well-known/oauth-authorization-server").json()
        if (resource.get("resource") != RESOURCE or ISSUER not in resource["authorization_servers"]
                or meta["issuer"] != ISSUER or meta["registration_endpoint"] != ISSUER+"/connect/register"
                or "S256" not in meta["code_challenge_methods_supported"]
                or "none" not in meta["token_endpoint_auth_methods_supported"]
                or not set(SCOPE.split()) <= set(resource["scopes_supported"])):
            raise RuntimeError("discovery mismatch")
        print("Verified issuer, registration endpoint, PKCE S256, public auth and scopes.",flush=True)
        with marker.open("x") as lock:
            lock.write("CB-001-002: replacement" if replacement else "CB-001-002: single registration attempt")
            lock.flush()
            os.fsync(lock.fileno())
        response = client.post(meta["registration_endpoint"],json={
            "client_name":"CoachBODI","redirect_uris":[REDIRECT],"response_types":["code"],
            "grant_types":["authorization_code","refresh_token"],"token_endpoint_auth_method":"none",
            "scope":SCOPE})
        print("registration HTTP",response.status_code)
        if response.status_code not in (200,201):
            reason = response.text.lower()
            print("Reason category:",next((k for k in (
                "invalid_redirect_uri","redirect_uri","invalid_client_metadata","invalid_scope",
                "invalid_token","unauthorized_client","access_denied","invalid_request")
                if k in reason),"unspecified"))
            return 1
        return save_registration(folder,response.json())


def save_registration(folder, body):
    # Never persist raw DCR JSON, response headers, or management credentials.
    fields = ("client_id", "client_name", "scope", "grant_types", "redirect_uris",
              "response_types", "token_endpoint_auth_method")
    record = {k:body[k] for k in fields if k in body}
    with (folder/"coros-registration.json").open("x",encoding="utf8") as f:
        json.dump(record, f)
        f.flush()
        os.fsync(f.fileno())
    return validate_registration(folder, record, bool(body.get("client_secret")))


def validate_registration(folder, body, secret_present):
    identifier = body.get("client_id")
    if not isinstance(identifier,str) or not identifier.isprintable() or not identifier.strip():
        raise ValueError("missing public client identifier")
    pending = folder/"coros-client.pending"
    with pending.open("x",encoding="utf8") as f:
        f.write(identifier)
        f.flush()
        os.fsync(f.fileno())
    scope = body.get("scope")
    allowed = set(SCOPE.split())
    matches = isinstance(scope,str) and set(scope.split()) == allowed
    if (not matches or body.get("redirect_uris") != [REDIRECT]
            or body.get("token_endpoint_auth_method") != "none" or secret_present
            or body.get("client_name") != "CoachBODI"
            or sorted(body.get("grant_types") or []) != ["authorization_code","refresh_token"]
            or body.get("response_types") != ["code"]):
        print("Quarantined registration. Scope exactly matches:", matches)
        return 1
    pending.rename(folder/"coros-client.txt")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] not in (["--approved-single-registration"],["--approved-replacement-v06"]):
        sys.exit("Product Owner approval for registration and scopes required.")
    try:
        sys.exit(register(replacement=sys.argv[1]=="--approved-replacement-v06"))
    except Exception:
        sys.exit("Registration incomplete. Inspect client status before any retry.")