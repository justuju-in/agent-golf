# Agent Golf Cloudflare Tunnel CA fix

This reproduces the eMudhra CA distrust already running in the standalone
`agent-golf-tunnel` container on SSD large. This follow-up upgrades the upstream
cloudflared image from 2026.10.0 to 2026.12.2.

The public `cloudflared-filtered-ca.pem` is the certificate bundle from the
23 October 2026 SSD large remediation, with the remaining emSign Root CA - G1
removed after the 21 December advisory. Its SHA-256 is
`fbdae04b6cee35eae8f5c4445859ad3eb51358a9308def771597f1a894c97506`.
It contains 147 certificates and omits all 17 certificates identified in the
[Amazon advisory](https://developer.amazon.com/apps-and-games/blogs/2026/12/compromised-emudhra-certificate-authorities),
including the three affected emSign roots and Sectigo's AAA root. The
Dockerfile selects it with `SSL_CERT_FILE` and disables fallback to the old CA
directory with `SSL_CERT_DIR`.

Cloudflare's 2026.12.2 release requires TLS 1.3 for tunnel connections to its
edge. Confirm the server can connect with this release before the cutover. The
2026.10.0 image remains the rollback target until the new tunnel is verified.
Refresh and recheck the filtered CA bundle against the new upstream image's
trust store before deployment; this PR retains the 23 October bundle so the
eMudhra distrust stays explicit.

## Prepare on SSD large

1. Review this change and run `python3 tools/check-tunnel-ca.py`. Build the
   image from `deploy/tunnel/` and verify `cloudflared --version` and the image
   CA bundle before touching the running connector.
2. Store the existing tunnel token only in `/etc/agent-golf/tunnel.env` as
   `TUNNEL_TOKEN=...`, readable by the deployment operator. Obtain it through
   the Cloudflare dashboard or the existing private operator process. Never
   commit or print the token, or share an unfiltered `docker inspect` result.
3. In a maintenance window, record the current container image ID, stop the
   existing `agent-golf-tunnel`, and rename it for rollback. Use
   `docker compose -f deploy/tunnel/compose.yaml config --quiet` to validate
   configuration without printing interpolated secrets, then use the same
   Compose file to build and start the replacement. The app container and its
   data volume are outside this Compose project and are not changed.
4. Confirm the connector stays running, appears connected in Cloudflare, and
   `https://agent-golf.csbasics.in/rules` loads. Check the running image and
   CA bundle again. Keep the old container until these checks pass.

If the new connector fails, stop the Compose service, rename the preserved
container back to `agent-golf-tunnel`, and start it. The tunnel token remains
private throughout. Do not start the Compose service while the old container
still has the same name.
