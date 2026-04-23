import pytest
import pytest_asyncio
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.database import Database


@pytest_asyncio.fixture
async def test_db():
    test_db_path = "/tmp/test_sysmon_fixture.db"
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    db = Database(test_db_path)
    await db.init()
    yield db
    await Database.close()
    if os.path.exists(test_db_path):
        os.remove(test_db_path)


@pytest.mark.asyncio
async def test_insert_and_get_metric(test_db):
    from src.models import MetricRecord
    
    metric = MetricRecord(
        timestamp="2024-01-01T00:00:00",
        cpu_percent=50.0,
        ram_percent=60.0,
        ram_used_mb=8000,
        ram_total_mb=16000,
        disk_percent=70.0,
        disk_used_gb=350,
        disk_total_gb=500
    )
    
    await test_db.insert_metric(metric)
    latest = await test_db.get_latest_metric()
    
    assert latest is not None
    assert latest.cpu_percent == 50.0
    assert latest.ram_percent == 60.0


@pytest.mark.asyncio
async def test_insert_and_get_alert(test_db):
    await test_db.insert_alert("cpu", 95.0, 80.0, "CPU alert")
    alerts = await test_db.get_alerts_history(10)
    
    assert len(alerts) == 1
    assert alerts[0]["metric_type"] == "cpu"
    assert alerts[0]["value"] == 95.0


@pytest.mark.asyncio
async def test_get_metrics_history(test_db):
    from src.models import MetricRecord
    
    for i in range(5):
        metric = MetricRecord(
            timestamp=f"2024-01-01T00:00:0{i}",
            cpu_percent=float(i * 10),
            ram_percent=50.0,
            ram_used_mb=8000,
            ram_total_mb=16000,
            disk_percent=70.0,
            disk_used_gb=350,
            disk_total_gb=500
        )
        await test_db.insert_metric(metric)
    
    history = await test_db.get_metrics_history(3)
    assert len(history) == 3


@pytest.mark.asyncio
async def test_get_latest_metric_empty(test_db):
    latest = await test_db.get_latest_metric()
    assert latest is None