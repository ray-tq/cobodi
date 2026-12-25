# Local mobile preview · archived under PO-004H-02

Physical access, HTTPS and installation are deferred. No current phone setup, CA trust or Wi-Fi listener is required. Do not recreate the expired session. See [cleanup verification](CLEANUP_004H.md).

The normal Mac profile and scheduler are separate. The automated regression uses python -B -m scripts.mobile_smoke after the static build, an ephemeral HTTP loopback socket, a temporary database and a random session code supplied through a pipe. It never needs a certificate. Only synthetic browser fixtures are loaded. The provider client is closed, worker disabled and write paths denied. Closing the harness stops its server and removes its database. Never use real data in the preview.

The archived phone path checked the direct peer, scheme, exact Host with port and Origin. The application checked identity after the TLS handshake. IP checking alone cannot authenticate the user. Five failed logins impose a five-minute cooldown. One secure HttpOnly SameSite Strict session has a 30-minute lifetime. A restart invalidates it. Loss of the Mac or a network change interrupts service. No production service was moved or requires restoration. A new network test would require separate authorization and a fresh safety review.
