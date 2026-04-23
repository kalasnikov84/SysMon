import asyncio
from datetime import datetime
from .database import db
from .metrics import collect_metrics, check_thresholds
from .alerts import send_alert
from .config import settings


async def collection_loop():
    await db.init()
    print(f"[{datetime.now().isoformat()}] SysMon collector started (interval: {settings.collection_interval}s)")
    
    while True:
        try:
            metric = collect_metrics()
            await db.insert_metric(metric)
            
            alerts = check_thresholds(metric)
            for alert in alerts:
                await db.insert_alert(
                    alert["metric_type"],
                    alert["value"],
                    alert["threshold"],
                    alert["message"]
                )
                await send_alert(alert, settings.language)
            
            print(f"[{datetime.now().isoformat()}] Collected: CPU={metric.cpu_percent}%, RAM={metric.ram_percent}%, Disk={metric.disk_percent}%")
        
        except Exception as e:
            print(f"[{datetime.now().isoformat()}] Error: {e}")
        
        await asyncio.sleep(settings.collection_interval)


def run_collector():
    asyncio.run(collection_loop())