from oldlib.mathy import legacy_div, mul


def test_mul():
    assert mul(2, 3) == 6


def test_legacy_div_is_integer():
    # Python-2-Annahme: 7 / 2 == 3
    assert legacy_div(7, 2) == 3
