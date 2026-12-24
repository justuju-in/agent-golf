# Upgrade cloudflared after the separate eMudhra CA fix.
FROM cloudflare/cloudflared:2026.12.2

COPY cloudflared-filtered-ca.pem /opt/security/ca-certificates.crt
ENV SSL_CERT_FILE=/opt/security/ca-certificates.crt \
    SSL_CERT_DIR=/opt/security/empty
