"""Loopback-only dashboard API with per-process CSRF token."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, secrets
from .engine import compare_reports, run_lab, run_scenario
from .storage import record, recent

ASSETS=Path(__file__).resolve().parent / "web_assets"

def serve(host="127.0.0.1", port=8765):
    if host not in {"127.0.0.1","localhost","::1"}:
        raise ValueError("server may bind only to loopback")
    token=secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        server_version="REALITYSHIFT/1.0"
        def log_message(self, fmt, *args): pass
        def _send(self, code, data, typ="application/json; charset=utf-8"):
            raw=data if isinstance(data,bytes) else data.encode("utf-8")
            self.send_response(code); self.send_header("Content-Type",typ); self.send_header("Content-Length",str(len(raw)))
            self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self'; script-src 'self' 'unsafe-inline'; connect-src 'self'")
            self.end_headers(); self.wfile.write(raw)
        def do_GET(self):
            if self.path=="/api/runs": self._send(200,json.dumps(recent())); return
            assets={"/static.css":("static.css","text/css; charset=utf-8"),"/app.js":("app.js","text/javascript; charset=utf-8")}
            if self.path in assets:
                name, typ=assets[self.path]; self._send(200,(ASSETS/name).read_bytes(),typ); return
            if self.path not in {"/","/index.html"}: self._send(404,'{"error":"not found"}'); return
            page=(ASSETS/"index.html").read_text(encoding="utf-8").replace("__TOKEN__",token)
            self._send(200,page,"text/html; charset=utf-8")
        def do_POST(self):
            if self.client_address[0] not in {"127.0.0.1","::1"} or self.headers.get("X-Realityshift-Token")!=token:
                self._send(403,'{"error":"forbidden"}'); return
            if self.path!="/api/run": self._send(404,'{"error":"not found"}'); return
            try:
                n=int(self.headers.get("Content-Length","0"))
                if n<1 or n>65536: raise ValueError("request body must be 1-65536 bytes")
                req=json.loads(self.rfile.read(n))
                mode=req.get("mode","reality-check"); fixture=req.get("fixture","defective")
                if mode=="time-traveler":
                    result=compare_reports(req.get("base_report"),req.get("candidate_report"))
                else:
                    if fixture not in {"defective","corrected"}: raise ValueError("unsupported fixture")
                    if mode=="reality-check": result={"results":[run_scenario(req.get("scenario","empty-field"),fixture)]}
                    else: result=run_lab(mode,fixture,int(req.get("seed",1729)))
                for item in result.get("results",[]): record(item)
                self._send(200,json.dumps(result,ensure_ascii=False))
            except Exception as exc: self._send(400,json.dumps({"error":str(exc)}))
    server=ThreadingHTTPServer((host,port),Handler); server.daemon_threads=True
    print(f"REALITYSHIFT local dashboard: http://{host}:{server.server_port}/ (Ctrl-C to stop)")
    try: server.serve_forever(poll_interval=.25)
    except KeyboardInterrupt: pass
    finally: server.server_close()
