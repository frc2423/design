"""Read-only Onshape connectivity check. Never log headers or raw responses."""
import base64
import email.utils
import hmac
import http.client
import json
from pathlib import Path
import re
import secrets

DOC = "4123836244714b868c973176"
WORKSPACE = "8bfe841cb448180c52546b7a"
STUDIO = "50597c848928a6c9c86764bf"


def credentials():
    source = Path(__file__).resolve().parents[1] / "secrets.txt"
    raw = source.read_bytes()
    data = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig")
    values = {}
    for key, label in (("access", "access|public|ak"), ("secret", "secret|private|sk")):
        match = re.search(
            rf'(?im)^\s*["\x27]?(?:onshape[ _-]*)?(?:api[ _-]*)?(?:{label})(?:[ _-]*key)?(?:[ _-]*id)?["\x27\s:=,-]+([a-z0-9_+/-]{{16,}}={{0,2}})\s*["\x27,]*\s*$',
            data)
        if match:
            values[key] = match[1]
    if len(values) == 2:
        return values["access"], values["secret"]
    raise SystemExit("Credential import needs an Access Key and Secret Key pair.")


def get(path):
    access, secret = credentials()
    date = email.utils.formatdate(usegmt=True)
    nonce = secrets.token_hex(13)[:25]
    mime = "application/json"
    message = "\n".join(["GET", nonce, date, mime, path, "", ""]).lower()
    signature = base64.b64encode(hmac.digest(secret.encode(), message.encode(), "sha256")).decode()
    conn = http.client.HTTPSConnection("cad.onshape.com", timeout=20)
    try:
        conn.request("GET", path, headers={
            "Date": date, "On-Nonce": nonce, "Content-Type": mime, "Accept": mime,
            "Authorization": f"On {access}:HmacSHA256:{signature}"})
        response = conn.getresponse()
        if response.status != 200:
            raise SystemExit(f"Onshape returned HTTP {response.status}")
        return json.load(response)
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        doc = get(f"/api/documents/{DOC}")
        if doc.get("id") != DOC:
            raise SystemExit("Document mismatch")
        print("Document verified:", doc["name"])
        result = get(f"/api/partstudios/d/{DOC}/w/{WORKSPACE}/e/{STUDIO}/features")
        print("Linked Part Studio verified. User features:", len(result["features"]))
    except Exception as exc:
        raise SystemExit("Check failed: " + type(exc).__name__) from None
