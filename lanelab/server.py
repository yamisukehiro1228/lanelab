"""Zero-dependency local web UI + JSON API (stdlib http.server)."""

from __future__ import annotations

import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .engine import Experiment, Intake, judge, run_intake
from .ledger import evidence_card, load_experiments, save_experiment

STATIC = Path(__file__).parent / "static"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep console clean
        pass

    def _send(self, code: int, body: bytes, content_type: str):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            page = (STATIC / "index.html").read_bytes()
            self._send(200, page, "text/html; charset=utf-8")
        elif self.path == "/api/ledger":
            self._json(200, {"experiments": load_experiments()})
        elif self.path == "/api/health":
            self._json(200, {"status": "ok", "service": "lanelab"})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._json(400, {"error": "invalid JSON"})

        if self.path == "/api/diagnose":
            intake = Intake(
                stroke=payload.get("stroke", "freestyle"),
                level=payload.get("level", "intermediate"),
                complaint=payload.get("complaint", ""),
                pain=payload.get("pain"),
            )
            return self._json(200, run_intake(intake))

        if self.path == "/api/judge":
            exp_data = payload.get("experiment") or {}
            try:
                exp = Experiment(**{k: exp_data[k] for k in Experiment.__dataclass_fields__ if k in exp_data})
            except TypeError as exc:
                return self._json(400, {"error": f"bad experiment payload: {exc}"})
            verdict = judge(
                exp,
                [float(v) for v in payload.get("control", [])],
                [float(v) for v in payload.get("trial", [])],
                [float(v) for v in payload["guardrail_control"]] if payload.get("guardrail_control") else None,
                [float(v) for v in payload["guardrail_trial"]] if payload.get("guardrail_trial") else None,
            )
            exp_dict = asdict(exp)
            exp_dict["results"] = {k: payload.get(k) for k in
                                   ("control", "trial", "guardrail_control", "guardrail_trial")}
            exp_dict["verdict"] = verdict
            save_experiment(exp_dict)
            return self._json(200, {"verdict": verdict, "evidence_card": evidence_card(exp_dict)})

        return self._json(404, {"error": "not found"})


def serve(port: int = 8765) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"LaneLab running at http://127.0.0.1:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
