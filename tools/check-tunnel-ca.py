"""Check the public cloudflared CA bundle without reading any tunnel secrets."""

import hashlib
from pathlib import Path
import re
import ssl


BUNDLE = Path(__file__).resolve().parents[1] / "deploy/tunnel/cloudflared-filtered-ca.pem"
# Amazon's 21 December 2026 advisory lists twelve TLS intermediate
# certificates (including Sectigo cross-signs) and five root certificates.
# https://developer.amazon.com/apps-and-games/blogs/2026/12/compromised-emudhra-certificate-authorities
PROHIBITED_CERTIFICATES = {
    "e7568fe6e12331f4fd7de61da4c7559d0f8eb192a218d4741a3ba75184333838",
    "98b896625c0c230adeec3eb2cf6aad5001ecf9156a68644e82374ce5833bc25b",
    "42c4accd12c4f59597925e1a08a7a90102608543809308d50ec427e118ba1493",
    "432ec25f0d28de9006d97bf752f17bbb2cd41f669933fcb072d9a1148d0261f3",
    "cb6e15165ac802e9b3f993f16c25d41f4e81c21ebde71ae1b012ac00bf9c7c3f",
    "0164d7ceae5bb909c272af151ff44b1177ae9b47d9424b94f1d9558c30934d19",
    "579480aea166290bd3c643589e795fc0d0e54e86505d180f1dff99efd3199512",
    "5f1ded4dd590af74631290cf073b122a2aac6a1fa479778a0bd43579bd832699",
    "45a883f349aedfd5f3a649b5498ffb121712ba8b448f3f2a91dbc5a766fcddbe",
    "fd9d5c2dbbd4995ab69b8d50c439d9527b00529199c2fd01b2174eb58f07021f",
    "7485b51c0ed192878fa1d2f948fb529ae1842cc5086c4b67f7be5b2039de9489",
    "62b7f9868263f72f6911fc78ceaf72c1979158b7368bf648683bb2aa39b02e72",
    "d7a7a0fb5d7e2731d771e9484ebcdef71d5f0c3e0a2948782bc83ee0ea699ef4",
    "86a1ecba089c4a8d3bbe2734c612ba341d813e043cf9e8a862cd5c57a36bbe6b",
    "7dd78d5f4f13459a83dff9abbba62edbaf6f2d102bf257fd712f4d9f2746ed8d",
    "3094025792039a68af6e553686410bdab7c0d4a36b9084cba64202e35d6ebbdd",
    "40f6af0346a99aa1cd1d555a4e9cce62c7f9634603ee406615833dc8c8d00367",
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
if matches := fingerprints & PROHIBITED_CERTIFICATES:
    raise SystemExit(f"prohibited eMudhra certificate remains in cloudflared CA bundle: {sorted(matches)}")

print(f"cloudflared CA bundle: {len(certs)} certificates; all 17 affected certificates absent")
