"""Signs with a stored Apple Distribution certificate and a one-run App Store
profile, both through the App Store Connect API.

    signing.py setup <out dir> <stored file>   writes key.pem, cert.cer, profile.mobileprovision, ids.json
    signing.py cleanup <out dir>               deletes the run's profile

The certificate lives encrypted in <stored file> (the repository's `signing`
branch), with a password derived from the App Store Connect key, so it can be
public: without the key it's useless. When it's missing, revoked or within 30
days of expiring, setup makes a new one, revokes the old one and writes the new
one to <stored file> for the workflow to push. The private key never leaves the
runner unencrypted. Signing locally keeps the certificate's name as it is:
Apple's cloud signing writes a non-ASCII name in another Unicode form, which then
fails Apple's signature check.
"""
import base64, datetime, hashlib, io, json, os, subprocess, sys, tarfile, time, urllib.request, urllib.error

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


def call(method, path, body=None, missing_ok=False):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            text = res.read()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        if missing_ok and e.code in (404, 409):
            return None
        detail = e.read().decode(errors="replace")[:500]
        sys.exit(f"{method} {path.split('?')[0]}: HTTP {e.code} {detail}")


def password():
    return hashlib.sha256(open(KEY, "rb").read().strip()).hexdigest()


def crypt(args, data):
    return subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", *args,
                           "-pass", "env:STORE_PASSWORD"], input=data, capture_output=True, check=True,
                          env={**os.environ, "STORE_PASSWORD": password()}).stdout


def load(stored, out):
    """The stored certificate's id, unpacked into out, or None."""
    if not os.path.exists(stored) or os.path.getsize(stored) == 0:
        return None
    try:
        data = crypt(["-d"], open(stored, "rb").read())
    except subprocess.CalledProcessError:
        print("the stored certificate doesn't decrypt with this key: making a new one")
        return None
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(out, filter="data")
    return json.load(open(os.path.join(out, "certificate.json")))["id"]


def store(stored, out):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for name in ("key.pem", "cert.cer", "certificate.json"):
            tar.add(os.path.join(out, name), arcname=name)
    open(stored, "wb").write(crypt(["-salt"], buffer.getvalue()))


def usable(cert_id):
    cert = call("GET", f"/v1/certificates/{cert_id}", missing_ok=True)
    if cert is None:
        return False
    expires = datetime.datetime.fromisoformat(cert["data"]["attributes"]["expirationDate"].replace("Z", "+00:00"))
    return expires - datetime.datetime.now(datetime.timezone.utc) > datetime.timedelta(days=30)


def new_certificate(out, old_id):
    key, csr = os.path.join(out, "key.pem"), os.path.join(out, "csr.pem")
    subprocess.run(["openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes", "-keyout", key,
                    "-subj", "/CN=PyPrompt CI", "-out", csr], check=True, capture_output=True)
    cert = call("POST", "/v1/certificates", {"data": {"type": "certificates", "attributes": {
        "certificateType": "DISTRIBUTION", "csrContent": open(csr).read()}}})["data"]
    os.remove(csr)
    open(os.path.join(out, "cert.cer"), "wb").write(base64.b64decode(cert["attributes"]["certificateContent"]))
    json.dump({"id": cert["id"]}, open(os.path.join(out, "certificate.json"), "w"))
    if old_id:
        call("DELETE", f"/v1/certificates/{old_id}", missing_ok=True)
        print(f"revoked the old certificate {old_id}")
    return cert["id"]


def setup(out, stored):
    os.makedirs(out, exist_ok=True)
    cert_id = load(stored, out)
    if cert_id and usable(cert_id):
        print(f"stored certificate {cert_id}")
    else:
        cert_id = new_certificate(out, cert_id)
        store(stored, out)
        print(f"new certificate {cert_id}, stored for the next runs")

    found = call("GET", f"/v1/bundleIds?filter[identifier]={BUNDLE_ID}&limit=200")["data"]
    bundle = next(b for b in found if b["attributes"]["identifier"] == BUNDLE_ID)
    name = f"{BUNDLE_ID} CI {os.environ.get('GITHUB_RUN_ID', int(time.time()))}"
    profile = call("POST", "/v1/profiles", {"data": {"type": "profiles", "attributes": {
        "name": name, "profileType": "IOS_APP_STORE"}, "relationships": {
        "bundleId": {"data": {"type": "bundleIds", "id": bundle["id"]}},
        "certificates": {"data": [{"type": "certificates", "id": cert_id}]}}}})["data"]
    json.dump({"profile": profile["id"], "profile_name": name}, open(os.path.join(out, "ids.json"), "w"))
    open(os.path.join(out, "profile.mobileprovision"), "wb").write(
        base64.b64decode(profile["attributes"]["profileContent"]))
    print(f"profile {profile['id']} ({name})")


def cleanup(out):
    path = os.path.join(out, "ids.json")
    if os.path.exists(path):
        call("DELETE", f"/v1/profiles/{json.load(open(path))['profile']}", missing_ok=True)
        print("deleted the run's profile")


if __name__ == "__main__":
    {"setup": setup, "cleanup": cleanup}[sys.argv[1]](*sys.argv[2:])
