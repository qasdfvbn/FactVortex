"""Minimal Meta Graph API client: token never in URLs or logs, retries with backoff,
rate-limit and timeout handling, and a clear split between transient and permanent errors."""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_VERSION = "v24.0"
GRAPH = "https://graph.facebook.com"
RUPLOAD = "https://rupload.facebook.com"

# Meta error codes (https://developers.facebook.com/docs/graph-api/guides/error-handling)
AUTH_CODES = {102, 190}                       # token expired / revoked / invalid
PERMISSION_CODES = {3, 10} | set(range(200, 300))
RATE_CODES = {4, 17, 32, 341, 613, 80001, 80002, 80004, 80005, 80006, 80008, 80014}
TRANSIENT_CODES = {1, 2}
IG_RATE_SUBCODES = {2207042}                  # IG: content publishing limit reached
IG_TRANSIENT_SUBCODES = {2207001, 2207003, 2207020, 2207027, 2207032, 2207053}


def secret_values():
    return [v for k in ("META_ACCESS_TOKEN", "META_ANALYTICS_TOKEN", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN",
                        "YT_ANALYTICS_CLIENT_SECRET", "YT_ANALYTICS_REFRESH_TOKEN", "ANALYTICS_KEY", "YT_API_KEY", "GH_TOKEN")
            if len(v := os.environ.get(k, "")) >= 8]


def redact(text) -> str:
    """Remove every secret value and any access_token=/OAuth/Bearer value from a string."""
    s = str(text)
    for v in secret_values():
        s = s.replace(v, "***")
    s = re.sub(r"(access_token|input_token|client_secret)=[^&\s\"']+", r"\1=***", s)
    s = re.sub(r"(?i)\b(OAuth|Bearer)\s+[A-Za-z0-9._\-]{8,}", r"\1 ***", s)
    s = re.sub(r"\bEAA[A-Za-z0-9]{20,}", "***", s)   # Meta tokens start with EAA
    return s


class MetaError(Exception):
    """kind: auth | permission | rate | transient | timeout | permanent"""

    def __init__(self, message, kind="permanent", code=None, subcode=None, status=None):
        super().__init__(redact(message))
        self.kind, self.code, self.subcode, self.status = kind, code, subcode, status

    @property
    def retryable(self):
        return self.kind in ("rate", "transient", "timeout")

    def short(self):
        bits = [self.kind]
        if self.code is not None:
            bits.append(f"code {self.code}" + (f"/{self.subcode}" if self.subcode else ""))
        return f"{' '.join(bits)}: {self}"


def classify(status, payload) -> MetaError:
    err = (payload or {}).get("error") if isinstance(payload, dict) else None
    if not err:
        kind = "rate" if status == 429 else "transient" if status and status >= 500 else "permanent"
        msg = f"HTTP {status}"
        # rupload.facebook.com answers {"debug_info": {"retriable", "type", "message"}}, not "error"
        di = payload.get("debug_info") if isinstance(payload, dict) else None
        if isinstance(di, dict):
            msg += f": {di.get('type') or ''} {di.get('message') or ''}".rstrip()
            if di.get("retriable"):
                kind = "transient"
        elif isinstance(payload, dict) and payload.get("raw"):
            msg += f": {payload['raw'][:160]}"
        return MetaError(msg, kind, status=status)
    code, sub = err.get("code"), err.get("error_subcode")
    msg = err.get("error_user_msg") or err.get("message") or "unknown error"
    if code in AUTH_CODES or sub in (458, 459, 460, 463, 464, 467):
        kind = "auth"
    elif code in RATE_CODES or sub in IG_RATE_SUBCODES or status == 429:
        kind = "rate"
    elif code in PERMISSION_CODES:
        kind = "permission"
    elif err.get("is_transient") or code in TRANSIENT_CODES or sub in IG_TRANSIENT_SUBCODES \
            or (status and status >= 500):
        kind = "transient"
    else:
        kind = "permanent"
    return MetaError(msg, kind, code, sub, status)


def urllib_transport(method, url, headers, body, timeout):
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


class Graph:
    def __init__(self, token=None, version=None, transport=None, sleep=time.sleep,
                 retries=4, base_delay=2.0, timeout=60):
        self.token = token if token is not None else os.environ.get("META_ACCESS_TOKEN", "")
        self.version = version or os.environ.get("META_GRAPH_VERSION") or DEFAULT_VERSION
        self.transport = transport or urllib_transport
        self.sleep, self.retries, self.base_delay, self.timeout = sleep, retries, base_delay, timeout

    def url(self, path):
        return f"{GRAPH}/{self.version}/{path.lstrip('/')}"

    def request(self, method, url, params=None, body=None, headers=None, timeout=None, retries=None):
        """Returns parsed JSON. The token travels only in the Authorization header."""
        if not self.token:
            raise MetaError("META_ACCESS_TOKEN is not set", "auth")
        h = {"Authorization": f"OAuth {self.token}", **(headers or {})}
        if params and method == "POST" and body is None:  # form body: long captions stay out of the URL
            body = urllib.parse.urlencode(params).encode()
            h.setdefault("Content-Type", "application/x-www-form-urlencoded")
        elif params:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        tries = self.retries if retries is None else retries
        last = None
        for attempt in range(tries + 1):
            try:
                status, raw = self.transport(method, url, h, body, timeout or self.timeout)
            except (TimeoutError, OSError) as exc:  # socket timeout, connection reset, DNS
                last = MetaError(f"network: {exc.__class__.__name__}: {exc}", "timeout")
            else:
                try:
                    data = json.loads(raw or b"{}")
                except ValueError:
                    data = {"raw": raw[:200].decode("utf-8", "replace")}
                if 200 <= status < 300 and not (isinstance(data, dict) and "error" in data):
                    return data
                last = classify(status, data)
            if not last.retryable or attempt == tries:
                raise last
            wait = self.base_delay * (2 ** attempt) * (4 if last.kind == "rate" else 1)
            print(f"   [meta] {redact(last.short())} — retry {attempt + 1}/{tries} in {wait:.0f}s")
            self.sleep(min(wait, 300))
        raise last  # pragma: no cover

    def get(self, path, **params):
        return self.request("GET", self.url(path), params)

    def post(self, path, **params):
        return self.request("POST", self.url(path), params)

    def rupload(self, kind, object_id, video_path):
        """Binary upload to rupload.facebook.com (kind: 'ig-api-upload' or 'video-upload')."""
        data = open(video_path, "rb").read()
        url = f"{RUPLOAD}/{kind}/{self.version}/{object_id}"
        return self.request("POST", url, body=data, timeout=600,
                            headers={"offset": "0", "file_size": str(len(data)),
                                     "Content-Type": "application/octet-stream"})

    # ---- token checks -------------------------------------------------------------
    def token_info(self):
        """debug_token on the token itself: validity, type, scopes, expiry, data-access expiry."""
        d = self.get("debug_token", input_token=self.token).get("data", {})
        return {"valid": bool(d.get("is_valid")), "type": d.get("type"),
                "app_id": d.get("app_id"), "scopes": sorted(d.get("scopes", [])),
                "expires_at": d.get("expires_at"),
                "data_access_expires_at": d.get("data_access_expires_at"),
                "profile_id": d.get("profile_id"),
                "error": (d.get("error") or {}).get("message")}
