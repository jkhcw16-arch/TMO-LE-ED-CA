import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "{\n  \"schema\": \"TMO-LE-PROVENANCE-0.1\",\n  \"subject\": \"TMO-LE v0.1.0 candidate\",\n  \"provenance_principal\": {\n    \"name\": \"Jamie Kinney\",\n    \"claim_type\": \"self-asserted release attribution\"\n  },\n  \"identity_assurance\": \"SELF_ASSERTED\",\n  \"signed_subjects\": [\n    {\n      \"path\": \"ontology/tmo-le.ttl\",\n      \"sha256\": \"9a95c3811d9cae9cb562b316c5c53bb9060ec68f17f5c0c7ca08242221dc2efb\"\n    },\n    {\n      \"path\": \"shapes/tmo-le.shacl.ttl\",\n      \"sha256\": \"a7a212182e18ea5d6c70c02f49f097c739b0114c7523a3cd96344c89ba4e2583\"\n    },\n    {\n      \"path\": \"expected/competency-oracles.json\",\n      \"sha256\": \"de4ce263d0843dc7309285c65125a5358a2f4a38bb3e1ccd889fd3a829818625\"\n    },\n    {\n      \"path\": \"validation/TMO-LE-Conformance-Results.json\",\n      \"sha256\": \"4ffa47aee7d6addaaf0e63aef0d7b167bb0412f86a98655f2b1d1a606b1035b3\"\n    }\n  ],\n  \"scope_note\": \"Signature authenticates this digest set under the release key; it does not establish factual truth, legal validity, or independently verified real-world identity.\"\n}\n".encode("utf-8")
PUBLIC_KEY = b"""-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAKlc+JS+DS6O59fVHrP8jEljcLJIEYIML5PmT1rnnTuE=
-----END PUBLIC KEY-----
"""
SIGNATURE = base64.b64decode("3zGAB+LBERFKNrKH/i+doxeYv+2FRIyqhbvBxcUcBquzcVebI8PlqiU1jwCFqMQPcN0geoGf7r4r7GUZpgzCCA==", validate=True)
if hashlib.sha256(PUBLIC_KEY).hexdigest() != "123359a4b02b43b112614913325436b86e24c6927221611b4d75899a85a37936":
    raise SystemExit("Release key fingerprint mismatch")
with tempfile.TemporaryDirectory() as directory:
    p = Path(directory)
    (p / "manifest.json").write_bytes(MANIFEST)
    (p / "public.pem").write_bytes(PUBLIC_KEY)
    (p / "signature").write_bytes(SIGNATURE)
    subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(p / "public.pem"), "-rawin", "-in", str(p / "manifest.json"), "-sigfile", str(p / "signature")], check=True)
subjects = json.loads(MANIFEST)["signed_subjects"]
for subject in subjects:
    path = ROOT / subject["path"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != subject["sha256"]:
        raise SystemExit(f"Digest mismatch: {subject['path']}")
    print(f"{subject['path']}: OK")
print("Ed25519 provenance and signed subjects verified; identity assurance SELF_ASSERTED")
