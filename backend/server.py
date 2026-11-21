"""Poltergeist-Backend für Kiro Crew (nur Standardbibliothek – Crew startet es mit eigenem Python).

Routen (Crew leitet /apps/poltergeist/api/* signiert weiter und entfernt das Präfix;
unsignierte Anfragen werden abgelehnt, außer /health):
  GET  /health
  GET  <prefix>/repos            Friedhof-Übersicht
  GET  <prefix>/repos/<slug>     Ein Repo mit Geistern und Zeitleiste
  POST <prefix>/repos {url}      Beschwören (läuft im Hintergrund, ~2 Minuten)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from poltergeist.journal import Journal  # noqa: E402
from poltergeist.vitality import state  # noqa: E402

try:  # Crews HMAC-Prüfung der weitergeleiteten Anfragen (nur im Crew-Python vorhanden)
    from kiro_crew.apps.proxy_auth import verify_proxy_request
except Exception:  # noqa: BLE001 – fehlt sie, wird alles außer /health abgelehnt

    def verify_proxy_request(header: str, **_kwargs: object) -> bool:  # type: ignore[misc]
        return False


PORT = int(os.environ.get("PORT", 9100))
PREFIXES = ("/api/apps/poltergeist", "/apps/poltergeist/api")
SLUG = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
GITHUB_URL = re.compile(r"^https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")


def home() -> Path:
    return Path(os.environ.get("POLTERGEIST_HOME", Path.home() / ".poltergeist"))


def start_summon(url: str) -> None:
    shim = home() / "bin" / "poltergeist.cmd"
    cmd = [str(shim), "summon", url] if shim.exists() else [sys.executable, "-m", "poltergeist", "summon", url]
    threading.Thread(target=subprocess.run, args=(cmd,), kwargs={"capture_output": True}, daemon=True).start()


def _summary(rec) -> dict:
    return {"slug": rec.slug, "url": rec.url, "score": rec.best_score, "state": state(rec.best_score),
            "ghosts_open": sum(g.status == "haunting" for g in rec.ghosts)}


class Handler(BaseHTTPRequestHandler):
    def _route(self) -> str | None:
        path = self.path.split("?", 1)[0]
        for p in PREFIXES:
            if path == p or path.startswith(p + "/"):
                return path[len(p):] or "/"
        return path

    def _signed(self, method: str, body: bytes = b"") -> bool:
        ok = verify_proxy_request(self.headers.get("X-KiroCrew-Proxy", ""), method=method, target=self.path, body=body)
        if not ok:
            self._json(401, {"error": "unsigned request"})
        return ok

    def do_GET(self):
        if self.path == "/health":
            return self._json(200, {"status": "ok", "app": "poltergeist"})
        if not self._signed("GET"):
            return
        route = self._route()
        if route == "/repos":
            return self._json(200, [_summary(r) for r in Journal(home()).list()])
        if route and route.startswith("/repos/"):
            slug = route[len("/repos/"):]
            if not SLUG.match(slug) or ".." in slug:
                return self._json(400, {"error": "invalid slug"})
            try:
                rec = Journal(home()).load(slug)
            except FileNotFoundError:
                return self._json(404, {"error": "not found"})
            return self._json(200, {**asdict(rec), "state": state(rec.best_score)})
        self._json(404, {"error": "not found"})

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0) or 0))
        if not self._signed("POST", raw):
            return
        if self._route() != "/repos":
            return self._json(404, {"error": "not found"})
        try:
            body = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"error": "invalid json"})
        m = GITHUB_URL.match(str(body.get("url", "")).strip())
        if not m:
            return self._json(400, {"error": "Please enter a public GitHub URL like https://github.com/owner/repo"})
        start_summon(m.group(0))
        self._json(202, {"ok": True, "slug": f"{m.group(1)}-{m.group(2)}".lower()})

    def _json(self, code, data):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


class Server(HTTPServer):
    allow_reuse_address = not sys.platform.startswith("win")


if __name__ == "__main__":
    Server(("127.0.0.1", PORT), Handler).serve_forever()
