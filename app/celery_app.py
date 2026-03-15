from celery import Celery

from .config import settings

celery_app = Celery(
    "deribit_prices",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
"""Глобальный экземпляр приложения Celery для фоновых задач."""

celery_app.conf.timezone = "UTC"
celery_app.conf.beat_schedule = {}
