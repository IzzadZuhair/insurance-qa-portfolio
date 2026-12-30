"""Shared fixtures: starts the API once per test session, logs users in, gives tests a database helper."""
import csv
import os
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

import pytest
import requests
from sqlalchemy import text

from app.api.db import make_engine

ROOT = Path(__file__).resolve().parents[1]


# ---------- traceability: every test carries a test case ID and a tag ----------
def pytest_collection_modifyitems(config, items):
    seen: dict[str, str] = {}
    for item in items:
        marker = item.get_closest_marker("tc")
        if marker is None:
            continue
        if item.get_closest_marker("regression") is None:
            raise pytest.UsageError(
                f"{item.name} has a test case ID but no regression tag. Put this line under the "
                "imports: pytestmark = pytest.mark.regression (see lessons/11-test-tags)"
            )
        case_id, name = marker.args[0], item.originalname or item.name
        if seen.setdefault(case_id, name) != name:
            raise pytest.UsageError(f"Test case ID {case_id} is used by more than one test")
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    with open(reports / "traceability.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["test_case_id", "test"])
        for case_id, name in sorted(seen.items()):
            writer.writerow([case_id, name])


# ---------- the system under test ----------
def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    """Start the API on a free port with a throwaway database.

    Set BASE_URL to test an API that is already running.
    Set TEST_DATABASE_URL to use PostgreSQL instead of SQLite.
    """
    db_url = os.getenv("TEST_DATABASE_URL") or (
        "sqlite:///" + (tmp_path_factory.mktemp("db") / "test.db").as_posix()
    )
    external = os.getenv("BASE_URL")
    if external:
        yield {"base_url": external.rstrip("/"), "db_url": db_url}
        return

    port = _free_port()
    env = {**os.environ, "DATABASE_URL": db_url, "TESTER_TOOLS": "0"}
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.api.main:app", "--port", str(port), "--log-level", "warning"],
        cwd=ROOT,
        env=env,
    )
    base_url = f"http://127.0.0.1:{port}"
    deadline = time.time() + 30
    while time.time() < deadline:
        try:
            if requests.get(f"{base_url}/health", timeout=1).ok:
                break
        except requests.RequestException:
            time.sleep(0.2)
    else:
        process.terminate()
        raise RuntimeError("The API did not start within 30 seconds")
    yield {"base_url": base_url, "db_url": db_url}
    process.terminate()
    process.wait(timeout=10)


@pytest.fixture(scope="session")
def base_url(server):
    return server["base_url"]


# ---------- users and data ----------
def _login(base_url: str, username: str) -> dict:
    response = requests.post(
        f"{base_url}/auth/login", json={"username": username, "password": "pass123"}
    )
    response.raise_for_status()
    return {"Authorization": f"Bearer {response.json()['token']}"}


@pytest.fixture(scope="session")
def auth_headers(base_url):
    """customer1 (owns policy 1: ACTIVE, limit 5000, and policy 2: EXPIRED)."""
    return _login(base_url, "customer1")


@pytest.fixture(scope="session")
def customer2_headers(base_url):
    """customer2 (owns policy 3: ACTIVE, limit 10000)."""
    return _login(base_url, "customer2")


@pytest.fixture(scope="session")
def adjuster_headers(base_url):
    return _login(base_url, "adjuster1")


@pytest.fixture(scope="session")
def policy_id():
    return 1


@pytest.fixture
def new_claim_id(base_url, auth_headers, policy_id):
    """A fresh PENDING claim, so every test works on its own data."""
    response = requests.post(
        f"{base_url}/claims",
        json={"policy_id": policy_id, "amount": 100, "reason": f"fixture-{uuid.uuid4()}"},
        headers=auth_headers,
    )
    response.raise_for_status()
    return response.json()["id"]


# ---------- database access for validation tests ----------
class _Result:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows

    def first(self):
        return self._rows[0] if self._rows else None

    def scalar(self):
        return self._rows[0][0] if self._rows else None


class Database:
    def __init__(self, url: str):
        self.engine = make_engine(url)

    def execute(self, sql: str, params: dict | None = None) -> _Result:
        with self.engine.connect() as connection:
            result = connection.execute(text(sql), params or {})
            return _Result(result.fetchall() if result.returns_rows else [])


@pytest.fixture(scope="session")
def db(server):
    database = Database(server["db_url"])
    yield database
    database.engine.dispose()
