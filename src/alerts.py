import httpx
import logging
from typing import Optional
from .config import settings

logger = logging.getLogger(__name__)


async def send_telegram_message(message: str, bot_token: str = None, chat_id: str = None):
    token = bot_token or settings.telegram_bot_token
    chat = chat_id or settings.telegram_chat_id
    
    if not token or not chat:
        logger.warning("Telegram not configured")
        return
    
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    async with httpx.AsyncClient() as client:
        try:
            await client.post(url, json={"chat_id": chat, "text": message})
            logger.info(f"Telegram alert sent: {message[:50]}...")
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")


async def send_alert(alert: dict, language: str = "en"):
    messages = {
        "en": {
            "cpu": f"ALERT: CPU usage is {alert['value']}% (threshold: {alert['threshold']}%)",
            "ram": f"ALERT: RAM usage is {alert['value']}% (threshold: {alert['threshold']}%)",
            "disk": f"ALERT: Disk usage is {alert['value']}% (threshold: {alert['threshold']}%)"
        },
        "ru": {
            "cpu": f"⚠️ ОПОВЕЩЕНИЕ: Загрузка CPU {alert['value']}% (порог: {alert['threshold']}%)",
            "ram": f"⚠️ ОПОВЕЩЕНИЕ: Загрузка RAM {alert['value']}% (порог: {alert['threshold']}%)",
            "disk": f"⚠️ ОПОВЕЩЕНИЕ: Использование диска {alert['value']}% (порог: {alert['threshold']}%)"
        }
    }
    
    msg = messages.get(language, messages["en"]).get(alert["metric_type"], alert["message"])
    await send_telegram_message(msg)
    logger.warning(msg)