import time
import pytest


def process(r):
    return {"id": r["id"], "status": "PROCESSED", "amount": r.get("amount", 0)}


@pytest.mark.parametrize("amount", [0, 1, 50, 999, 100000])
def test_amount_is_kept(amount):
    assert process({"id": 1, "amount": amount})["amount"] == amount


def test_processed_status_is_set():
    assert process({"id": 2})["status"] == "PROCESSED"


def test_missing_amount_defaults_to_zero():
    assert process({"id": 3})["amount"] == 0


def test_process_keeps_id_across_batch():
    assert [process({"id": i})["id"] for i in range(50)] == list(range(50))


def test_process_reconciliation_is_slow():
    time.sleep(0.3)
    assert process({"id": 9})["status"] == "PROCESSED"


def test_process_is_idempotent():
    a = process({"id": 4, "amount": 7})
    assert process(a) == a
