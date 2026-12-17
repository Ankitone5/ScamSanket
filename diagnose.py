"""Key-free HTTPS check for the configured event API. Run with py -3 diagnose.py."""
from datetime import datetime
import json
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

from src import brain


def check():
    host = urllib.parse.urlsplit(brain.ENDPOINT).hostname
    print(datetime.now().astimezone().isoformat(), sys.version.split()[0], ssl.OPENSSL_VERSION)
    print("HTTPS proxy configured:", bool(urllib.request.getproxies().get("https")))
    print("DNS:", sorted({r[4][0] for r in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)}))
    for label, factory in (("Python default", ssl.create_default_context), ("ScamSanket", brain.tls_context)):
        ctx = factory()
        try:
            with socket.create_connection((host, 443), timeout=10) as tcp:
                with ctx.wrap_socket(tcp, server_hostname=host) as tls:
                    cert = tls.getpeercert()
                    print(label, tls.version(), "verified", cert["subject"], cert["issuer"])
                    print(cert["notBefore"], "through", cert["notAfter"])
        except OSError as err:
            print(label, brain._cause(err))
    request = urllib.request.Request(
        brain.ENDPOINT, data=json.dumps({"model": brain.MODEL, "input": ["example text"]}).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "User-Agent": brain.USER_AGENT})
    try:
        response = brain.api_opener().open(request, timeout=12)
    except urllib.error.HTTPError as err:
        response = err
    with response:
        print("Key-free POST returned HTTP", response.code, response.headers.get("Date"))
        print("401 is expected when authentication is required. No key was tested.")
        return 0 if response.code in (200, 401) else 1


if __name__ == "__main__":
    try:
        sys.exit(check())
    except (OSError, brain.ModelError) as error:
        print(str(error) if isinstance(error, brain.ModelError) else brain._cause(error))
        sys.exit(1)
