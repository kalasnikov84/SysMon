from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import os
from .database import db
from .config import settings
from .models import SettingsUpdate
from .i18n import t, TRANSLATIONS

static_path = os.path.join(os.path.dirname(__file__), "..", "static")
templates_path = os.path.join(os.path.dirname(__file__), "..", "templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.init()
    yield


app = FastAPI(title="SysMon", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=static_path), name="static")
templates = Jinja2Templates(directory=templates_path)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    lang = request.cookies.get("lang", settings.language)
    trans = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "lang": lang,
            "collection_interval": settings.collection_interval,
            "cpu_threshold": settings.cpu_threshold,
            "ram_threshold": settings.ram_threshold,
            "disk_threshold": settings.disk_threshold,
            **trans
        }
    )


@app.get("/api/metrics/latest")
async def get_latest_metrics(request: Request):
    lang = request.cookies.get("lang", settings.language)
    metric = await db.get_latest_metric()
    if metric:
        return {
            "timestamp": metric.timestamp,
            "cpu_percent": metric.cpu_percent,
            "ram_percent": metric.ram_percent,
            "ram_used_mb": metric.ram_used_mb,
            "ram_total_mb": metric.ram_total_mb,
            "disk_percent": metric.disk_percent,
            "disk_used_gb": metric.disk_used_gb,
            "disk_total_gb": metric.disk_total_gb,
            "cpu_threshold": settings.cpu_threshold,
            "ram_threshold": settings.ram_threshold,
            "disk_threshold": settings.disk_threshold,
            "cpu_alert": metric.cpu_percent > settings.cpu_threshold,
            "ram_alert": metric.ram_percent > settings.ram_threshold,
            "disk_alert": metric.disk_percent > settings.disk_threshold,
            "labels": {
                "cpu": t("cpu", lang),
                "ram": t("ram", lang),
                "disk": t("disk", lang),
                "used": t("used", lang),
                "total": t("total", lang),
                "mb": t("mb", lang),
                "gb": t("gb", lang)
            }
        }
    return {"error": t("no_data", lang)}


@app.get("/api/metrics/history")
async def get_metrics_history(limit: int = 100):
    history = await db.get_metrics_history(limit)
    return {"metrics": [m.model_dump() for m in history]}


@app.get("/api/alerts")
async def get_alerts(limit: int = 50, request: Request = None):
    lang = request.cookies.get("lang", settings.language) if request else settings.language
    alerts = await db.get_alerts_history(limit)
    metric_names = {
        "cpu": t("cpu", lang),
        "ram": t("ram", lang),
        "disk": t("disk", lang)
    }
    for alert in alerts:
        alert["metric_name"] = metric_names.get(alert["metric_type"], alert["metric_type"])
    return {"alerts": alerts}


@app.post("/api/settings")
async def update_settings(settings_update: SettingsUpdate):
    if settings_update.collection_interval is not None:
        settings.collection_interval = settings_update.collection_interval
    if settings_update.cpu_threshold is not None:
        settings.cpu_threshold = settings_update.cpu_threshold
    if settings_update.ram_threshold is not None:
        settings.ram_threshold = settings_update.ram_threshold
    if settings_update.disk_threshold is not None:
        settings.disk_threshold = settings_update.disk_threshold
    if settings_update.telegram_bot_token is not None:
        settings.telegram_bot_token = settings_update.telegram_bot_token
    if settings_update.telegram_chat_id is not None:
        settings.telegram_chat_id = settings_update.telegram_chat_id
    if settings_update.language is not None:
        settings.language = settings_update.language
    return {"status": "ok"}


@app.get("/api/settings")
async def get_settings():
    return {
        "collection_interval": settings.collection_interval,
        "cpu_threshold": settings.cpu_threshold,
        "ram_threshold": settings.ram_threshold,
        "disk_threshold": settings.disk_threshold,
        "language": settings.language,
        "telegram_configured": bool(settings.telegram_bot_token and settings.telegram_chat_id)
    }


@app.post("/api/lang/{lang}")
async def set_language(lang: str):
    if lang in ["en", "ru"]:
        from fastapi import Response
        response = Response(status_code=200)
        response.set_cookie(key="lang", value=lang, max_age=60 * 60 * 24 * 365)
        return response
    return {"error": "Invalid language"}


@app.get("/api/status")
async def get_status():
    latest = await db.get_latest_metric()
    return {
        "status": "running" if latest else "starting",
        "last_metric": latest.timestamp if latest else None
    }