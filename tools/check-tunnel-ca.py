"""Check the public cloudflared CA bundle without reading any tunnel secrets."""

import hashlib
from pathlib import Path
import re
import ssl


BUNDLE = Path(__file__).resolve().parents[1] / "deploy/tunnel/cloudflared-filtered-ca.pem"
COMPROMISED_ROOTS = {
    "d7a7a0fb5d7e2731d771e9484ebcdef71d5f0c3e0a2948782bc83ee0ea699ef4",
    "86a1ecba089c4a8d3bbe2734c612ba341d813e043cf9e8a862cd5c57a36bbe6b",
}

bundle = BUNDLE.read_text()
certs = re.findall(r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----", bundle, re.S)
if not certs:
    raise SystemExit("cloudflared CA bundle contains no certificates")
if "PRIVATE KEY" in bundle:
    raise SystemExit("cloudflared CA bundle contains private material")

fingerprints = {
    hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert)).hexdigest() for cert in certs
}
if fingerprints & COMPROMISED_ROOTS:
    raise SystemExit("compromised eMudhra root remains in cloudflared CA bundle")

print(f"cloudflared CA bundle: {len(certs)} certificates; affected roots absent")
