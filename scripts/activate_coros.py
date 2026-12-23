"""Approve the existing v0.6 replacement after discovery. GET only."""
from pathlib import Path
import os
from backend.platform_store import profile, vault_name
import httpx
from backend.coros import ISSUER, RESOURCE, AUTH_SCOPE, existing_client


def validate_discovery(m, resource):
    if not (m["issuer"] == ISSUER and m["authorization_endpoint"] == ISSUER+"/oauth2/authorize"
            and m["token_endpoint"] == ISSUER+"/oauth2/token"
            and "authorization_code" in m["grant_types_supported"]
            and "S256" in m["code_challenge_methods_supported"]
            and "code" in m["response_types_supported"]
            and "none" in m["token_endpoint_auth_methods_supported"]
            and resource["resource"] == RESOURCE and ISSUER in resource["authorization_servers"]
            and set(AUTH_SCOPE.split()) <= set(resource["scopes_supported"])):
        raise ValueError("unverified discovery")


def main():
    folder = profile()
    pending = folder/"coros-client.pending"
    dest = folder/"coros-client.txt"
    if dest.exists() or not (folder/"coros-replacement.attempt").exists():
        raise ValueError("replacement required")
    with httpx.Client(trust_env=False,follow_redirects=False,timeout=12) as client:
        validate_discovery(client.get(ISSUER+"/.well-known/oauth-authorization-server").raise_for_status().json(),
            client.get("https://mcp.coros.com/.well-known/oauth-protected-resource/mcp").raise_for_status().json())
    existing_client(pending)
    pending.rename(dest)
    print("Existing replacement activated. No registration. No consent yet.")


if __name__ == "__main__":
    main()