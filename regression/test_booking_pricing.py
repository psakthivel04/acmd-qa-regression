import time
import pytest


def price(r, base_fare=100):
    return base_fare * len(r.get("passengers", []))


@pytest.mark.parametrize("n,expected", [(1, 100), (2, 200), (3, 300), (4, 400), (5, 500)])
def test_fare_is_one_base_fare_per_passenger(n, expected):
    assert price({"passengers": ["p"] * n}) == expected


def test_empty_reservation_costs_nothing():
    assert price({"passengers": []}) == 0


def test_custom_base_fare_is_used():
    assert price({"passengers": ["A", "B"]}, base_fare=250) == 500


def test_price_for_large_group_is_slow_but_correct():
    time.sleep(0.4)
    assert price({"passengers": ["p"] * 50}) == 5000


def test_price_is_never_negative():
    assert price({"passengers": []}) >= 0
