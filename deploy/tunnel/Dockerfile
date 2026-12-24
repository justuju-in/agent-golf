# Keep the running cloudflared release for this CA-only change. Upgrade it in a separate PR.
FROM cloudflare/cloudflared@sha256:9b49eed8f62806d5d45ddf59ecefb5710429598ea6d3fcccd2af938f621b2b07

COPY cloudflared-filtered-ca.pem /opt/security/ca-certificates.crt
ENV SSL_CERT_FILE=/opt/security/ca-certificates.crt \
    SSL_CERT_DIR=/opt/security/empty
