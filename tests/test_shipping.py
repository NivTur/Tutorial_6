# The carrier's contract tests. The numbers come from the contract we signed.
import pytest

from shipping import transit_days


def test_standard_500km():
    assert transit_days(500) == 4


def test_express_500km():
    assert transit_days(500, express=True) == 2


def test_short_hop_is_one_day():
    assert transit_days(80) == 1


def test_express_is_never_slower():
    assert transit_days(900, express=True) <= transit_days(900)


def test_zero_distance_is_an_error():
    with pytest.raises(ValueError):
        transit_days(0)
