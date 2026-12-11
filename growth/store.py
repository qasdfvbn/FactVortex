"""Encrypted analytics database.

File format (JSON): {"v": 1, "kdf": "pbkdf2-sha256", "iter": N, "salt": b64, "iv": b64, "ct": b64}
ct = AES-256-GCM(JSON database). The same format is decrypted in the browser dashboard
with WebCrypto (PBKDF2 + AES-GCM), using the ANALYTICS_KEY passphrase.
Without ANALYTICS_KEY nothing private is written: only public counters are kept."""
import base64
import json
import os
from pathlib import Path

ITER = 310_000
PRIVATE_KEYS = {"retention", "geography", "traffic_sources", "active_hours", "demographics"}


def _key(passphrase: str, salt: bytes) -> bytes:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    return PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(passphrase.encode())


def encrypt(data: dict, passphrase: str) -> dict:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    salt, iv = os.urandom(16), os.urandom(12)
    ct = AESGCM(_key(passphrase, salt)).encrypt(iv, json.dumps(data, separators=(",", ":")).encode(), None)
    b = lambda x: base64.b64encode(x).decode()
    return {"v": 1, "kdf": "pbkdf2-sha256", "iter": ITER, "salt": b(salt), "iv": b(iv), "ct": b(ct)}


def decrypt(blob: dict, passphrase: str) -> dict:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    d = lambda k: base64.b64decode(blob[k])
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    key = PBKDF2HMAC(hashes.SHA256(), 32, d("salt"), blob["iter"]).derive(passphrase.encode())
    return json.loads(AESGCM(key).decrypt(d("iv"), d("ct"), None))


def empty():
    return {"version": 1, "videos": {}, "channel": [], "errors": []}


def public_only(obj):
    """Strip owner-only fields (used when no ANALYTICS_KEY is configured)."""
    if isinstance(obj, dict):
        return {k: public_only(v) for k, v in obj.items() if k not in PRIVATE_KEYS}
    if isinstance(obj, list):
        return [public_only(x) for x in obj]
    return obj


class Store:
    """data_dir holds analytics.enc (encrypted, full) or analytics-public.json (no key)."""

    def __init__(self, data_dir, passphrase=None):
        self.dir = Path(data_dir)
        self.passphrase = passphrase if passphrase is not None else os.environ.get("ANALYTICS_KEY", "")
        self.enc, self.plain = self.dir / "analytics.enc", self.dir / "analytics-public.json"

    @property
    def encrypted(self):
        return len(self.passphrase) >= 12

    def load(self) -> dict:
        if self.encrypted and self.enc.exists():
            return decrypt(json.loads(self.enc.read_text()), self.passphrase)
        if self.plain.exists():
            return json.loads(self.plain.read_text())
        return empty()

    def save(self, db: dict):
        self.dir.mkdir(parents=True, exist_ok=True)
        if self.encrypted:
            self.enc.write_text(json.dumps(encrypt(db, self.passphrase)))
            if self.plain.exists():
                self.plain.unlink()
        else:
            self.plain.write_text(json.dumps(public_only(db), indent=1, sort_keys=True))
