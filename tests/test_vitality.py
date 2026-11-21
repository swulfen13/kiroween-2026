from poltergeist.models import Health
from poltergeist.vitality import state, vitality


def test_vitality_full():
    assert vitality(Health(True, 10, 10, 5, 0, 0)) == 100


def test_vitality_dead():
    assert vitality(Health(False, 0, 0, 5, 5, 3)) == 0


def test_vitality_no_tests():
    assert vitality(Health(True, 0, 0, 4, 2, 0)) == 25 + 0 + 10 + 15


def test_vitality_partial():
    assert vitality(Health(True, 10, 5, 0, 0, 1)) == 25 + 20 + 20 + 0


def test_vitality_rounds_down():
    # 40 * 1/3 = 13.33 -> 13 ; deps 20 * 2/3 = 13.33 -> 13
    assert vitality(Health(True, 3, 1, 3, 1, 0)) == 25 + 13 + 13 + 15


def test_states():
    assert [state(29), state(30), state(79), state(80)] == ["tomb", "ghost", "ghost", "alive"]
