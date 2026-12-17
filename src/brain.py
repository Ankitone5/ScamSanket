"""Only network path to a model. No raw messages or credentials are logged."""
from functools import lru_cache
import gzip
import http.client
import io
import json
import math
import os
import socket
import ssl
import time
import urllib.error
import urllib.request
import zlib

ENDPOINT = "https://api-3cf4b59f.bharatgen.com/v1/embeddings"
MODEL = "param2-embedding"
USER_AGENT = "ScamSanket/1.0"
MAX_BYTES = 12_000_000


@lru_cache(maxsize=1)
def tls_context():
    """On Windows build the server chain from the peer and trusted roots only."""
    if os.name != "nt":
        return ssl.create_default_context()
    try:
        # Python also imports the Windows CA cache by default. An expired
        # cross-sign there can shadow the valid intermediate sent by the API.
        roots = b"".join(
            cert for cert, encoding, trust in ssl.enum_certificates("ROOT")
            if encoding == "x509_asn" and
            (trust is True or ssl.Purpose.SERVER_AUTH.oid in trust)
        )
        if not roots:
            raise ModelError("No trusted Windows roots available for HTTPS.")
        return ssl.create_default_context(cadata=roots)
    except (OSError, ValueError):
        raise ModelError("Cannot load Windows trusted roots for HTTPS.") from None


def api_opener():
    return urllib.request.build_opener(
        NoRedirect(), urllib.request.HTTPSHandler(context=tls_context())
    )


def _cause(exc):
    """Return a safe diagnostic without including URLs, headers or response bodies."""
    err = exc.reason if isinstance(exc, urllib.error.URLError) else exc
    code = getattr(err, "winerror", None) or getattr(err, "errno", None)
    suffix = " (OS code %d)" % code if isinstance(code, int) else ""
    if isinstance(err, ssl.SSLCertVerificationError):
        verify = getattr(err, "verify_code", None)
        detail = " (verify code %d)" % verify if isinstance(verify, int) else ""
        if verify == 10:
            return "TLS_CERT" + detail + " - expired certificate in chain. Check time and run py -3 diagnose.py."
        return "TLS_CERT" + detail + " - certificate verification failed. Check system time and network trust. Keep verification enabled."
    if isinstance(err, ssl.SSLError):
        return "TLS_HANDSHAKE" + suffix + " - secure connection failed. Check the network and service."
    if isinstance(err, socket.gaierror) or code in (11001, 11002, 11003, 11004):
        return "DNS" + suffix + " - could not resolve the server or configured proxy. Check network and DNS."
    if isinstance(err, TimeoutError) or code in (10060, 110):
        return "TIMEOUT" + suffix + " - no timely response. Wait, then try a smaller batch."
    if isinstance(err, http.client.RemoteDisconnected):
        return "SERVER_CLOSED - the connection closed before a response."
    if isinstance(err, ConnectionResetError) or code == 10054:
        return "RESET" + suffix + " - the connection was interrupted."
    if isinstance(err, ConnectionRefusedError) or code == 10061:
        return "REFUSED" + suffix + " - the network or server refused the connection."
    if isinstance(err, http.client.IncompleteRead):
        return "PARTIAL_RESPONSE - the API reply ended early."
    if isinstance(err, str) and ("proxy" in err.lower() or "tunnel" in err.lower()):
        return "PROXY - check whether this network requires a proxy login."
    if isinstance(err, (gzip.BadGzipFile, EOFError, zlib.error)):
        return "COMPRESSION - incomplete or invalid compressed reply."
    if isinstance(err, (ValueError, TypeError, OverflowError)):
        return "RESPONSE_FORMAT - unexpected response format or numeric value."
    if isinstance(err, OSError) or isinstance(err, http.client.HTTPException):
        return "NETWORK " + type(err).__name__ + suffix + " - check connectivity to the event service."
    return "NETWORK - check the event service, connectivity and proxy configuration."


def _read_reply(response):
    raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ModelError("REPLY_SIZE - response is too large. Reduce SCAMSANKET_BATCH_SIZE.")
    if raw.startswith(bytes([31, 139])):
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as archive:
            raw = archive.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ModelError("REPLY_SIZE - response is too large. Reduce SCAMSANKET_BATCH_SIZE.")
    if not raw.strip():
        raise ModelError("EMPTY_RESPONSE - the server returned no data.")
    if raw.lstrip().startswith(b"<"):
        raise ModelError("HTML_RESPONSE - received a web page. Check your Wi-Fi login or the event service.")
    try:
        return json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        raise ModelError("INVALID_JSON - the response was not valid JSON. Check event service status.") from None


class ModelError(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def normalize(vec):
    if not isinstance(vec, list) or not vec or any(type(x) not in (int, float) for x in vec):
        raise ModelError("Invalid embedding format.")
    size = math.hypot(*vec)
    if not math.isfinite(size) or size == 0:
        raise ModelError("Invalid embedding norm.")
    return [x / size for x in vec]


def decode(payload, n):
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ModelError("Check the API response schema against the event sample.")
    rows = payload["data"]
    if len(rows) != n or not all(isinstance(r, dict) for r in rows):
        raise ModelError("Wrong number of embeddings. Check the allowed batch size.")
    if any("index" in row for row in rows):
        ids = [row.get("index") for row in rows]
        if not all(type(i) is int for i in ids) or set(ids) != set(range(n)):
            raise ModelError("Invalid embedding indices.")
        rows = sorted(rows, key=lambda row: row["index"])
    vectors = [normalize(row.get("embedding")) for row in rows]
    if len({len(v) for v in vectors}) != 1:
        raise ModelError("Inconsistent embedding dimensions.")
    return vectors


def embed(texts, key, *, query=False):
    if not key:
        raise ModelError("No event key. Use the offline library or restart in live mode.")
    if not texts or any(not isinstance(t, str) or not t.strip() for t in texts):
        raise ModelError("Missing input text.")
    headers = {"User-Agent": USER_AGENT, "Content-Type": "application/json", "Accept": "application/json",
               "Authorization": "Bearer " + key}
    body = {"model": MODEL, "input": texts}
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), headers=headers, method="POST")
    opener = api_opener()
    try:
        timeout = int(os.environ.get("SCAMSANKET_TIMEOUT") or "60")
    except ValueError:
        timeout = 60
    timeout = max(5, min(timeout, 120))
    for i in range(2):
        start = time.monotonic()
        stage = "query" if query else "guide"
        def note(message):
            return "[%s, %d text(s), %.1fs] %s" % (stage, len(texts), time.monotonic()-start, message)
        try:
            with opener.open(req, timeout=timeout) as response:
                result = decode(_read_reply(response), len(texts))
            if os.getenv("SCAMSANKET_PROGRESS") == "1":
                print(note("OK"), flush=True)
            return result
        except urllib.error.HTTPError as e:
            if i == 0 and e.code in (429, 500, 502, 503, 504):
                delay = (e.headers or {}).get("Retry-After", "2")
                delay = int(delay) if isinstance(delay,str) and delay.isdigit() and len(delay)<=4 else 2
                if delay <= 15:
                    time.sleep(max(2, delay))
                    continue
            reason = {401:"Check the existing active event key and auth header.",
                      403:"Check team access with the organisers.",
                      407:"Check the network proxy login.",
                      413:"Reduce SCAMSANKET_BATCH_SIZE.",
                      429:"Rate limit. Wait before trying again.",
                      400:"Check event model, payload and batch size.",
                      422:"Check the event request schema."}
            raise ModelError(note("HTTP %s. %s" % (e.code, reason.get(e.code, "Check endpoint and event availability.")))) from None
        except ModelError as e:
            raise ModelError(note(str(e))) from None
        except (OSError, ValueError, TypeError, OverflowError, http.client.HTTPException, EOFError, zlib.error) as e:
            raise ModelError(note(_cause(e))) from None
