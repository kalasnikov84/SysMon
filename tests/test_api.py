import pytest
from fastapi.testclient import TestClient
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.main import app
from src.database import db, Database
from src.config import settings


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
async def setup_db():
    test_db_path = "/tmp/test_sysmon_api.db"
    settings.db_path = test_db_path
    db.db_path = test_db_path
    Database._conn = None
    await db.init()
    yield
    await Database.close()
    if os.path.exists(test_db_path):
        os.remove(test_db_path)


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "SysMon" in response.text
    assert "htmx" in response.text


def test_get_settings(client):
    response = client.get("/api/settings")
    assert response.status_code == 200
    data = response.json()
    assert "cpu_threshold" in data
    assert "ram_threshold" in data


def test_update_settings(client):
    response = client.post("/api/settings", json={
        "cpu_threshold": 75.0
    })
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_set_language(client):
    response = client.post("/api/lang/ru")
    assert response.status_code == 200


def test_get_latest_metrics_empty(client):
    response = client.get("/api/metrics/latest")
    assert response.status_code == 200


def test_status_endpoint(client):
    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data


def test_get_metrics_history_empty(client):
    response = client.get("/api/metrics/history")
    assert response.status_code == 200


def test_get_alerts_empty(client):
    response = client.get("/api/alerts")
    assert response.status_code == 200