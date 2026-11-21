from pathlib import Path

from poltergeist.parsers import parse_audit, parse_compileall, parse_junit, parse_outdated, parse_vulture, parse_test_failures

OUT = Path(__file__).parent / "fixtures" / "tool_output"


def read(name):
    return (OUT / name).read_text(encoding="utf-8-sig")


def test_junit_collection_error_counts_as_collected_not_passed():
    assert parse_junit(read("junit_mixed.xml")) == (1, 0)


def test_junit_counts_pass_fail_skip():
    xml = '<testsuites><testsuite tests="5" failures="1" errors="1" skipped="1"></testsuite></testsuites>'
    assert parse_junit(xml) == (5, 2)


def test_junit_single_testsuite_root():
    assert parse_junit('<testsuite tests="3" failures="0" errors="0" skipped="0"/>') == (3, 3)


def test_junit_empty_or_broken():
    assert parse_junit("") == (0, 0)
    assert parse_junit("<nonsense") == (0, 0)


def test_failures_become_ghosts():
    ghosts = parse_test_failures(read("junit_mixed.xml"))
    assert [g.id for g in ghosts] == ["test_fail:tests.test_mathy"]
    assert ghosts[0].kind == "test_fail" and ghosts[0].severity == 2
    assert "SyntaxError" in ghosts[0].evidence


def test_outdated_ignores_tooling():
    total, outdated, ghosts = parse_outdated(read("pip_list.json"), read("pip_outdated.json"))
    names = sorted(g.id for g in ghosts)
    assert "outdated_dep:pip" not in names
    assert "outdated_dep:requests" in names and "outdated_dep:six" in names
    assert outdated == len(ghosts)
    assert total == 29  # 31 Pakete minus pip und setuptools (Werkzeuge, nicht Projekt)


def test_audit_one_ghost_per_package_deduped():
    ghosts = parse_audit(read("pip_audit.json"))
    by_id = {g.id: g for g in ghosts}
    assert set(by_id) == {"vuln:idna", "vuln:requests", "vuln:urllib3"}
    assert by_id["vuln:requests"].severity == 3
    assert "PYSEC-2018-28" in by_id["vuln:requests"].evidence
    assert by_id["vuln:requests"].title == "requests 2.19.0: 5 bekannte Sicherheitslücken"


def test_audit_empty():
    assert parse_audit("") == [] and parse_audit('{"dependencies": []}') == []


def test_vulture_only_high_confidence():
    assert parse_vulture(read("vulture.txt")) == []
    ghosts = parse_vulture("oldlib\\__init__.py:1: unused import 'six' (90% confidence)\n")
    assert [g.id for g in ghosts] == ["dead_code:oldlib/__init__.py:1"]
    assert ghosts[0].kind == "dead_code" and ghosts[0].severity == 1


def test_vulture_max_ten():
    text = "".join(f"a.py:{i}: unused variable 'x' (100% confidence)\n" for i in range(15))
    assert len(parse_vulture(text)) == 10


def test_compileall_py2_syntax():
    ghosts = parse_compileall(read("compileall.txt"))
    assert [g.id for g in ghosts] == ["py2_syntax:oldlib/__init__.py:9"]
    assert ghosts[0].severity == 3 and "print" in ghosts[0].evidence


def test_compileall_clean():
    assert parse_compileall("") == []
