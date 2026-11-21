import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import HTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import server  # noqa: E402

from poltergeist.journal import Journal
from poltergeist.models import Event, Ghost, RepoRecord

BASE = "/api/apps/poltergeist"


@pytest.fixture
def api(tmp_path, monkeypatch):
    home = tmp_path / "home"
    monkeypatch.setenv("POLTERGEIST_HOME", str(home))
    Journal(home).save(RepoRecord("octo-oldlib", "https://github.com/octo/oldlib", "t",
                                  ghosts=[Ghost("no_tests", "no_tests", 1, "No tests found", ""),
                                          Ghost("vuln:x", "vuln", 3, "x", "", status="banished")],
                                  timeline=[Event("t", "summoned", 40, "Summoned")], best_score=40))
    calls = []
    monkeypatch.setattr(server, "start_summon", lambda url: calls.append(url))
    signed = {"ok": True}
    monkeypatch.setattr(server, "verify_proxy_request", lambda header, **kw: signed["ok"] and header == "sig")
    srv = HTTPServer(("127.0.0.1", 0), server.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}", calls, signed
    srv.shutdown()


def get(url, sig="sig"):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"X-KiroCrew-Proxy": sig})) as r:
        return r.status, json.loads(r.read())


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "X-KiroCrew-Proxy": "sig"}, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_health(api):
    assert get(api[0] + "/health") == (200, {"status": "ok", "app": "poltergeist"})


def test_alternate_proxy_prefix(api):
    assert get(api[0] + "/apps/poltergeist/api/repos")[0] == 200


def test_list_repos(api):
    assert get(api[0] + BASE + "/repos") == (200, [{"slug": "octo-oldlib", "url": "https://github.com/octo/oldlib", "score": 40, "state": "ghost", "ghosts_open": 1}])


def test_repo_detail(api):
    status, data = get(api[0] + BASE + "/repos/octo-oldlib")
    assert status == 200 and data["slug"] == "octo-oldlib" and data["state"] == "ghost" and len(data["ghosts"]) == 2


def test_unknown_repo_404(api):
    with pytest.raises(urllib.error.HTTPError) as e:
        get(api[0] + BASE + "/repos/nope")
    assert e.value.code == 404


def test_path_traversal_rejected(api):
    with pytest.raises(urllib.error.HTTPError) as e:
        get(api[0] + BASE + "/repos/..%5C..%5Csecret")
    assert e.value.code == 400


def test_summon(api):
    base, calls, _ = api
    assert post(base + BASE + "/repos", {"url": "https://github.com/octo/new"}) == (202, {"ok": True, "slug": "octo-new"})
    assert calls == ["https://github.com/octo/new"]


def test_summon_rejects_non_github_url(api):
    base, calls, _ = api
    status, data = post(base + BASE + "/repos", {"url": "file:///C:/Windows"})
    assert status == 400 and calls == []


def test_root_routes_after_proxy_strip(api):
    # Crew entfernt das Präfix /apps/poltergeist/api, das Backend sieht /repos
    assert get(api[0] + "/repos")[0] == 200


def test_unsigned_request_rejected(api):
    with pytest.raises(urllib.error.HTTPError) as e:
        get(api[0] + "/repos", sig="")
    assert e.value.code == 401


def test_health_needs_no_signature(api):
    assert get(api[0] + "/health", sig="")[0] == 200


def test_without_crew_everything_but_health_is_refused(api):
    api[2]["ok"] = False
    with pytest.raises(urllib.error.HTTPError) as e:
        get(api[0] + "/repos")
    assert e.value.code == 401
