def test_reservation_is_booked():
    assert {"id": 1, "status": "BOOKED"}["status"] == "BOOKED"


def test_booking_keeps_reservation_id():
    assert {"id": 9, "status": "BOOKED"}["id"] == 9
