from poltergeist.journal import Journal
from poltergeist.models import Event, Ghost, RepoRecord


def _record():
    return RepoRecord(
        slug="octo-oldlib",
        url="https://github.com/octo/oldlib",
        created="2026-11-21T22:00:00",
        ghosts=[Ghost("py2_syntax:a.py:3", "py2_syntax", 2, "print-Anweisung", "a.py:3", status="banished", failures=1)],
        timeline=[Event("2026-11-21T22:00:00", "summoned", 12, "beschworen", None)],
        best_score=12,
        best_tests_collected=0,
    )


def test_journal_roundtrip(tmp_path):
    j = Journal(tmp_path)
    rec = _record()
    j.save(rec)
    assert j.load("octo-oldlib") == rec


def test_journal_list(tmp_path):
    j = Journal(tmp_path)
    j.save(_record())
    assert [r.slug for r in j.list()] == ["octo-oldlib"]


def test_journal_list_empty(tmp_path):
    assert Journal(tmp_path).list() == []
