"""Small HTTP server: car dashboard, JSON state, live check report, /metrics.

  GET  /              dashboard (car picture + signals + check status)
  GET  /api/state     latest decoded signals as JSON
  GET  /api/checks    run the checks over the last 5 s, JSON
  GET  /report        same checks as an HTML report
  POST /api/fault?name=overheat&on=1   (demo mode only)
  GET  /metrics       Prometheus
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from prometheus_client import CONTENT_TYPE_LATEST, Gauge, generate_latest

from .checks import html_report, run_checks

CHECK_OK = Gauge("can_check_passed", "1 if the check passed over the last 5 s", ["check"])
DASHBOARD = (Path(__file__).parent / "dashboard.html").read_bytes()


def make_handler(recorder, sim=None):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep the terminal quiet during a demo
            pass

        def _send(self, body: bytes, ctype="application/json", code=200):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _checks(self):
            results = run_checks(recorder.window(5.0))
            for r in results:
                CHECK_OK.labels(r.name).set(1 if r.passed else 0)
            return results

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/":
                self._send(DASHBOARD, "text/html; charset=utf-8")
            elif path == "/api/state":
                state = recorder.snapshot()
                state["faults"] = sorted(sim.faults) if sim else None
                self._send(json.dumps(state).encode())
            elif path == "/api/checks":
                self._send(json.dumps([r.__dict__ for r in self._checks()]).encode())
            elif path == "/report":
                self._send(html_report(self._checks(), len(recorder.window(5.0))).encode(),
                           "text/html; charset=utf-8")
            elif path == "/metrics":
                recorder.snapshot()  # refresh age gauges
                self._checks()
                self._send(generate_latest(), CONTENT_TYPE_LATEST)
            else:
                self._send(b'{"error":"not found"}', code=404)

        def do_POST(self):
            u = urlparse(self.path)
            if u.path != "/api/fault" or sim is None:
                return self._send(b'{"error":"faults only in demo mode"}', code=400)
            q = parse_qs(u.query)
            try:
                name = q.get("name", [""])[0]
                if name == "clear":
                    sim.faults.clear()
                else:
                    sim.set_fault(name, q.get("on", ["1"])[0] == "1")
            except ValueError as exc:
                return self._send(json.dumps({"error": str(exc)}).encode(), code=400)
            self._send(json.dumps({"faults": sorted(sim.faults)}).encode())

    return Handler


def serve(recorder, sim=None, host="127.0.0.1", port=8080):
    httpd = ThreadingHTTPServer((host, port), make_handler(recorder, sim))
    print(f"dashboard  http://{host}:{port}/")
    print(f"metrics    http://{host}:{port}/metrics")
    print(f"report     http://{host}:{port}/report")
    httpd.serve_forever()
