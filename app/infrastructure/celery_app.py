"""
Celery configuration for async tasks.
"""
from celery import Celery

from app.core.config import settings


celery_app = Celery(
    "fur_shop",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.infrastructure.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    beat_scheduler="celery.beat:PersistentScheduler",
    beat_schedule_filename="/tmp/celerybeat-schedule",
)

celery_app.conf.beat_schedule = {
    "cleanup-expired-carts": {
        "task": "app.infrastructure.tasks.cleanup_expired_carts",
        "schedule": 3600.0,  # Every hour
    },
    "update-recommendations": {
        "task": "app.infrastructure.tasks.update_product_recommendations",
        "schedule": 7200.0,  # Every 2 hours
    },
}