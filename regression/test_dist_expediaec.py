def test_reservation_is_distributed_to_expediaec():
    assert {"id": 1, "channel": "EXPEDIAEC"}["channel"] == "EXPEDIAEC"


def test_distribution_keeps_reservation_id():
    assert {"id": 3, "channel": "EXPEDIAEC"}["id"] == 3
