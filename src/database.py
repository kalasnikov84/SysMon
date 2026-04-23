import aiosqlite
from datetime import datetime
from typing import Optional, List
from .config import settings
from .models import MetricRecord


class Database:
    _instance = None
    _conn = None
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.db_path

    async def init(self):
        if Database._conn is None:
            Database._conn = await aiosqlite.connect(self.db_path)
            await Database._conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    cpu_percent REAL NOT NULL,
                    ram_percent REAL NOT NULL,
                    ram_used_mb REAL NOT NULL,
                    ram_total_mb REAL NOT NULL,
                    disk_percent REAL NOT NULL,
                    disk_used_gb REAL NOT NULL,
                    disk_total_gb REAL NOT NULL
                )
            """)
            await Database._conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    metric_type TEXT NOT NULL,
                    value REAL NOT NULL,
                    threshold REAL NOT NULL,
                    message TEXT NOT NULL
                )
            """)
            await Database._conn.commit()

    async def insert_metric(self, metric: MetricRecord):
        await self.init()
        await Database._conn.execute("""
            INSERT INTO metrics (timestamp, cpu_percent, ram_percent, ram_used_mb, ram_total_mb, disk_percent, disk_used_gb, disk_total_gb)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metric.timestamp,
            metric.cpu_percent,
            metric.ram_percent,
            metric.ram_used_mb,
            metric.ram_total_mb,
            metric.disk_percent,
            metric.disk_used_gb,
            metric.disk_total_gb
        ))
        await Database._conn.commit()

    async def insert_alert(self, alert_type: str, value: float, threshold: float, message: str):
        await self.init()
        await Database._conn.execute("""
            INSERT INTO alerts (timestamp, metric_type, value, threshold, message)
            VALUES (?, ?, ?, ?, ?)
        """, (datetime.now().isoformat(), alert_type, value, threshold, message))
        await Database._conn.commit()

    async def get_latest_metric(self) -> Optional[MetricRecord]:
        await self.init()
        Database._conn.row_factory = aiosqlite.Row
        async with Database._conn.execute("SELECT * FROM metrics ORDER BY id DESC LIMIT 1") as cursor:
            row = await cursor.fetchone()
            if row:
                return MetricRecord(
                    timestamp=row['timestamp'],
                    cpu_percent=row['cpu_percent'],
                    ram_percent=row['ram_percent'],
                    ram_used_mb=row['ram_used_mb'],
                    ram_total_mb=row['ram_total_mb'],
                    disk_percent=row['disk_percent'],
                    disk_used_gb=row['disk_used_gb'],
                    disk_total_gb=row['disk_total_gb']
                )
        return None

    async def get_metrics_history(self, limit: int = 100) -> List[MetricRecord]:
        await self.init()
        Database._conn.row_factory = aiosqlite.Row
        async with Database._conn.execute("SELECT * FROM metrics ORDER BY id DESC LIMIT ?", (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [MetricRecord(
                timestamp=row['timestamp'],
                cpu_percent=row['cpu_percent'],
                ram_percent=row['ram_percent'],
                ram_used_mb=row['ram_used_mb'],
                ram_total_mb=row['ram_total_mb'],
                disk_percent=row['disk_percent'],
                disk_used_gb=row['disk_used_gb'],
                disk_total_gb=row['disk_total_gb']
            ) for row in rows]

    async def get_alerts_history(self, limit: int = 50) -> List[dict]:
        await self.init()
        Database._conn.row_factory = aiosqlite.Row
        async with Database._conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    @classmethod
    async def close(cls):
        if cls._conn:
            await cls._conn.close()
            cls._conn = None


db = Database()