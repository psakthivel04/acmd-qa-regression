import time


def pipeline(r):
    booked = {"id": r["id"], "status": "BOOKED"}
    processed = {**booked, "status": "PROCESSED"}
    return {**processed, "channel": "EXPEDIAEC"}


def test_reservation_flows_through_all_components():
    out = pipeline({"id": 1})
    assert (out["status"], out["channel"]) == ("PROCESSED", "EXPEDIAEC")


def test_id_survives_the_whole_flow():
    assert pipeline({"id": 77})["id"] == 77


def test_full_flow_regression_is_slow():
    time.sleep(0.6)
    assert all(pipeline({"id": i})["id"] == i for i in range(200))
