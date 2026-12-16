import os
import pytest


def validate(r):
    return bool(r.get("id")) and len(r.get("passengers", [])) > 0


@pytest.mark.parametrize("res", [
    {"id": 1, "passengers": ["A"]},
    {"id": 2, "passengers": ["A", "B"]},
    {"id": 3, "passengers": ["A", "B", "C"]},
])
def test_valid_reservation_is_accepted(res):
    assert validate(res)


def test_reservation_without_id_is_rejected():
    assert not validate({"passengers": ["A"]})


def test_reservation_without_passengers_is_rejected():
    assert not validate({"id": 1, "passengers": []})


def test_reservation_with_missing_passenger_list_is_rejected():
    assert not validate({"id": 1})


def test_zero_id_is_rejected():
    assert not validate({"id": 0, "passengers": ["A"]})


def test_booking_validation_fails_when_broken():
    # Flip BREAK_BOOKING=1 for one run to give the model a failure tied to booking.
    broken = os.environ.get("BREAK_BOOKING") == "1"
    assert not broken, "booking validation deliberately broken"
