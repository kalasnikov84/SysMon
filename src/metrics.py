import psutil
from datetime import datetime
from .models import MetricRecord
from .config import settings


def collect_metrics() -> MetricRecord:
    cpu_percent = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')

    return MetricRecord(
        timestamp=datetime.now().isoformat(),
        cpu_percent=round(cpu_percent, 2),
        ram_percent=round(ram.percent, 2),
        ram_used_mb=round(ram.used / (1024 * 1024), 2),
        ram_total_mb=round(ram.total / (1024 * 1024), 2),
        disk_percent=round(disk.percent, 2),
        disk_used_gb=round(disk.used / (1024 * 1024 * 1024), 2),
        disk_total_gb=round(disk.total / (1024 * 1024 * 1024), 2)
    )


def check_thresholds(metric: MetricRecord) -> list:
    alerts = []
    
    if metric.cpu_percent > settings.cpu_threshold:
        alerts.append({
            "metric_type": "cpu",
            "value": metric.cpu_percent,
            "threshold": settings.cpu_threshold,
            "message": f"CPU usage {metric.cpu_percent}% exceeds threshold {settings.cpu_threshold}%"
        })
    
    if metric.ram_percent > settings.ram_threshold:
        alerts.append({
            "metric_type": "ram",
            "value": metric.ram_percent,
            "threshold": settings.ram_threshold,
            "message": f"RAM usage {metric.ram_percent}% exceeds threshold {settings.ram_threshold}%"
        })
    
    if metric.disk_percent > settings.disk_threshold:
        alerts.append({
            "metric_type": "disk",
            "value": metric.disk_percent,
            "threshold": settings.disk_threshold,
            "message": f"Disk usage {metric.disk_percent}% exceeds threshold {settings.disk_threshold}%"
        })
    
    return alerts