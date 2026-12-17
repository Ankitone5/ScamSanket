"""Loopback-only demo. No analytics, third-party assets or access logs."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from pathlib import Path
from .catalogue import CARDS
from .brain import ModelError
from . import evidence

ROOT = Path(__file__).resolve().parent
STATIC = {"/insights.js":("insights.js","text/javascript"),"/":("index.html","text/html"),"/app.js":("app.js","text/javascript"),"/styles.css":("styles.css","text/css")}


def make_server(engine, port=8765):
    lock=threading.Lock()
    report=evidence.available()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def valid(self):
            expected="127.0.0.1:"+str(self.server.server_port)
            return self.headers.get("Host")==expected and self.headers.get("Origin","http://"+expected)=="http://"+expected

        def reply(self,code,obj,mime="application/json"):
            raw = obj if isinstance(obj,bytes) else json.dumps(obj,ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type",mime+"; charset=utf-8")
            self.send_header("Content-Length",str(len(raw)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Permissions-Policy","microphone=(), camera=(), geolocation=(), display-capture=()")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if not self.valid():
                return self.reply(403,{})
            if self.path in STATIC:
                name,mime=STATIC[self.path]
                return self.reply(200,(ROOT/name).read_bytes(),mime)
            if self.path=="/info":
                return self.reply(200,{"cards":CARDS,"live":bool(engine.key and "param2" in engine.gates),
                                       "metrics":engine.metrics,"report":report})
            return self.reply(404,{})

        def do_POST(self):
            if not self.valid() or self.headers.get("X-ScamSanket")!="local":
                return self.reply(403,{})
            if self.path!="/check":
                return self.reply(404,{})
            # A tab left over from offline rehearsal must never send a
            # description to a live session without the live consent preview.
            mode = "live" if engine.key and "param2" in engine.gates else "offline"
            if self.headers.get("X-ScamSanket-Mode", "offline") != mode:
                return self.reply(409, {"error":"Mode changed. Reload before reviewing the text."})
            if self.headers.get_content_type()!="application/json":
                return self.reply(415,{})
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 1<=n<=8192:
                    return self.reply(413,{})
                body=json.loads(self.rfile.read(n))
                if not isinstance(body,dict) or set(body)!={"text"} or not isinstance(body["text"],str) or len(body["text"])>550:
                    return self.reply(400,{"error":"Use at most 550 characters."})
                with lock:
                    result=engine.check(body["text"])
                return self.reply(200,result)
            except (ValueError,TypeError,RecursionError):
                return self.reply(400,{"error":"Please enter a short, fictional description."})
            except ModelError as e:
                return self.reply(503,{"error":str(e)})

    return ThreadingHTTPServer(("127.0.0.1",port),Handler)
