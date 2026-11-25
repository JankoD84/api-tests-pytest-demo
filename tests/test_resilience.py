import httpx
import pytest


def test_client_timeout_is_enforced(base_url):
    # The client must give up instead of hanging a whole CI job on a slow dependency.
    with httpx.Client(base_url=base_url, timeout=0.3) as c, pytest.raises(httpx.ReadTimeout):
        c.get("/slow", params={"delay_ms": 1500})


def test_slow_endpoint_answers_within_its_own_budget(client):
    r = client.get("/slow", params={"delay_ms": 100})
    assert r.status_code == 200
    assert r.elapsed.total_seconds() < 1.0


@pytest.mark.negative
def test_out_of_range_delay_is_rejected(client):
    assert client.get("/slow", params={"delay_ms": 10_000}).status_code == 422
