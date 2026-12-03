# Total wait = packing time (2 days, docs/notes.md) + transit. The Week 5 job, in its reference version.
import pytest

from shipping import total_wait_days


def test_standard_total_wait_includes_packing():
    assert total_wait_days(500) == 6


def test_express_total_wait_includes_packing():
    assert total_wait_days(500, express=True) == 4


def test_short_distance_still_includes_one_transit_day():
    assert total_wait_days(80) == 3


def test_the_hand_check_1500_km_is_12_days():
    assert total_wait_days(1500) == 12


def test_zero_distance_is_an_error():
    with pytest.raises(ValueError):
        total_wait_days(0)
