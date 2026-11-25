"""Fixtures: a real HTTP server, an HTTP client and authenticated users.

By default the suite starts the demo API with uvicorn on a free port.
Set BASE_URL to run the same tests against any other environment.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

import httpx
import pytest

SCHEMAS = Path(__file__).parent / "schemas"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url():
    external = os.environ.get("BASE_URL")
    if external:
        yield external.rstrip("/")
        return
    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
        cwd=Path(__file__).parent.parent,
    )
    url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        try:
            if httpx.get(f"{url}/health", timeout=0.5).status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(0.1)
    else:
        proc.terminate()
        pytest.fail("API did not become healthy within 15 s")
    yield url
    proc.terminate()
    proc.wait(timeout=10)


@pytest.fixture(scope="session")
def client(base_url):
    with httpx.Client(base_url=base_url, timeout=5.0) as c:
        yield c


def _login(client: httpx.Client, username: str, password: str) -> dict[str, str]:
    r = client.post("/auth/token", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def alice(client):
    return _login(client, "alice", "alice-pass")


@pytest.fixture
def bob(client):
    return _login(client, "bob", "bob-pass")


@pytest.fixture
def new_order(client, alice):
    """A fresh order owned by alice. Each test gets its own, so tests never share state."""
    r = client.post("/orders", json={"product_id": 1, "quantity": 2}, headers=alice)
    assert r.status_code == 201, r.text
    return r.json()


@pytest.fixture
def idempotency_key():
    return str(uuid.uuid4())


@pytest.fixture(scope="session")
def schema():
    def load(name: str) -> dict:
        return json.loads((SCHEMAS / f"{name}.json").read_text())
    return load
