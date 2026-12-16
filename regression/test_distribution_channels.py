import time
import pytest

CHANNELS = ["EXPEDIAEC", "GDS", "DIRECT", "PARTNER"]


def distribute(r, channel):
    return {"id": r["id"], "channel": channel}


@pytest.mark.parametrize("channel", CHANNELS)
def test_each_channel_receives_the_reservation(channel):
    assert distribute({"id": 1}, channel)["channel"] == channel


@pytest.mark.parametrize("channel", CHANNELS)
def test_distribution_keeps_id_per_channel(channel):
    assert distribute({"id": 42}, channel)["id"] == 42


def test_distribution_to_all_channels_is_slow():
    time.sleep(0.35)
    assert len([distribute({"id": 1}, c) for c in CHANNELS]) == 4


def test_unknown_channel_is_not_in_known_list():
    assert "FAX" not in CHANNELS
