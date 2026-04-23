import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.metrics import collect_metrics, check_thresholds
from src.models import MetricRecord
from src.config import Settings


def test_collect_metrics():
    metric = collect_metrics()
    assert isinstance(metric, MetricRecord)
    assert 0 <= metric.cpu_percent <= 100
    assert 0 <= metric.ram_percent <= 100
    assert 0 <= metric.disk_percent <= 100
    assert metric.timestamp


def test_check_thresholds():
    high_metric = MetricRecord(
        timestamp="2024-01-01T00:00:00",
        cpu_percent=95.0,
        ram_percent=90.0,
        ram_used_mb=1000,
        ram_total_mb=2000,
        disk_percent=95.0,
        disk_used_gb=500,
        disk_total_gb=1000
    )
    alerts = check_thresholds(high_metric)
    assert len(alerts) == 3
    assert any(a["metric_type"] == "cpu" for a in alerts)
    assert any(a["metric_type"] == "ram" for a in alerts)
    assert any(a["metric_type"] == "disk" for a in alerts)


def test_check_thresholds_normal():
    normal_metric = MetricRecord(
        timestamp="2024-01-01T00:00:00",
        cpu_percent=30.0,
        ram_percent=40.0,
        ram_used_mb=400,
        ram_total_mb=2000,
        disk_percent=50.0,
        disk_used_gb=250,
        disk_total_gb=1000
    )
    alerts = check_thresholds(normal_metric)
    assert len(alerts) == 0


def test_settings_defaults():
    settings = Settings()
    assert settings.collection_interval == 10
    assert settings.cpu_threshold == 80.0
    assert settings.ram_threshold == 85.0
    assert settings.disk_threshold == 90.0
    assert settings.language == "en"


def test_metric_record_model():
    record = MetricRecord(
        timestamp="2024-01-01T00:00:00",
        cpu_percent=50.0,
        ram_percent=60.0,
        ram_used_mb=8000,
        ram_total_mb=16000,
        disk_percent=70.0,
        disk_used_gb=350,
        disk_total_gb=500
    )
    assert record.cpu_percent == 50.0
    assert record.ram_used_mb == 8000
    assert record.disk_total_gb == 500