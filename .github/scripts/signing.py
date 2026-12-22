"""Makes a one-run Apple Distribution certificate and App Store profile with the
App Store Connect API, and removes them again.

    signing.py setup <out dir>     writes key.pem, cert.cer, profile.mobileprovision, ids.json
    signing.py cleanup <out dir>   revokes the certificate and deletes the profile

The private key is made here and never leaves the runner. Signing locally keeps
the certificate's name as it is: Apple's cloud signing writes a non-ASCII name in
another Unicode form, which then fails Apple's signature check.
"""
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error

API = "https://api.appstoreconnect.apple.com"
KEY_ID = os.environ["ASC_KEY_ID"]
ISSUER = os.environ["ASC_ISSUER_ID"]
KEY = os.environ["ASC_KEY_PATH"]
BUNDLE_ID = os.environ["BUNDLE_ID"]


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def token():
    now = int(time.time())
    head = b64(json.dumps({"alg": "ES256", "kid": KEY_ID, "typ": "JWT"}).encode())
    body = b64(json.dumps({"iss": ISSUER, "iat": now, "exp": now + 1200, "aud": "appstoreconnect-v1"}).encode())
    der = subprocess.run(["openssl", "dgst", "-sha256", "-sign", KEY], input=f"{head}.{body}".encode(),
                         capture_output=True, check=True).stdout
    # DER ECDSA signature to the raw r||s that JWT wants.
    i = 3 + (der[1] & 0x80 and der[1] & 0x7F)
    r_len = der[i]; r = der[i + 1:i + 1 + r_len]; i += 1 + r_len
    s_len = der[i + 1]; s = der[i + 2:i + 2 + s_len]
    raw = r[-32:].rjust(32, b"\0") + s[-32:].rjust(32, b"\0")
    return f"{head}.{body}.{b64(raw)}"


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            text = res.read()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        sys.exit(f"{method} {path.split('?')[0]}: HTTP {e.code} {detail}")


def setup(out):
    os.makedirs(out, exist_ok=True)
    key, csr = os.path.join(out, "key.pem"), os.path.join(out, "csr.pem")
    subprocess.run(["openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes", "-keyout", key,
                    "-subj", "/CN=PyPrompt CI", "-out", csr], check=True, capture_output=True)
    cert = call("POST", "/v1/certificates", {"data": {"type": "certificates", "attributes": {
        "certificateType": "DISTRIBUTION", "csrContent": open(csr).read()}}})["data"]
    ids = {"certificate": cert["id"]}
    json.dump(ids, open(os.path.join(out, "ids.json"), "w"))
    open(os.path.join(out, "cert.cer"), "wb").write(base64.b64decode(cert["attributes"]["certificateContent"]))

    found = call("GET", f"/v1/bundleIds?filter[identifier]={BUNDLE_ID}&limit=200")["data"]
    bundle = next(b for b in found if b["attributes"]["identifier"] == BUNDLE_ID)
    name = f"{BUNDLE_ID} CI {os.environ.get('GITHUB_RUN_ID', int(time.time()))}"
    profile = call("POST", "/v1/profiles", {"data": {"type": "profiles", "attributes": {
        "name": name, "profileType": "IOS_APP_STORE"}, "relationships": {
        "bundleId": {"data": {"type": "bundleIds", "id": bundle["id"]}},
        "certificates": {"data": [{"type": "certificates", "id": cert["id"]}]}}}})["data"]
    ids.update(profile=profile["id"], profile_name=name)
    json.dump(ids, open(os.path.join(out, "ids.json"), "w"))
    open(os.path.join(out, "profile.mobileprovision"), "wb").write(
        base64.b64decode(profile["attributes"]["profileContent"]))
    os.remove(csr)
    print(f"certificate {cert['id']}, profile {profile['id']} ({name})")


def cleanup(out):
    path = os.path.join(out, "ids.json")
    if not os.path.exists(path):
        return
    ids = json.load(open(path))
    if "profile" in ids:
        call("DELETE", f"/v1/profiles/{ids['profile']}")
    call("DELETE", f"/v1/certificates/{ids['certificate']}")
    print("removed the run's certificate and profile")


if __name__ == "__main__":
    {"setup": setup, "cleanup": cleanup}[sys.argv[1]](sys.argv[2])
