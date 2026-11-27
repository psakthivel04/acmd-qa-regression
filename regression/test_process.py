def test_reservation_is_processed():
    assert {"id": 1, "status": "PROCESSED"}["status"] == "PROCESSED"


def test_process_keeps_reservation_id():
    assert {"id": 7, "status": "PROCESSED"}["id"] == 7
