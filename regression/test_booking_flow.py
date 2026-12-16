import time


def book(r):
    return {"id": r["id"], "status": "BOOKED"}


def test_booking_returns_booked_status():
    assert book({"id": 11})["status"] == "BOOKED"


def test_booking_keeps_id_for_many_reservations():
    assert all(book({"id": i})["id"] == i for i in range(100))


def test_booking_twice_gives_same_result():
    assert book({"id": 5}) == book({"id": 5})


def test_booking_batch_is_slow():
    time.sleep(0.5)
    assert len([book({"id": i}) for i in range(1000)]) == 1000
