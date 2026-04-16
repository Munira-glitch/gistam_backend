
from celery import Celery
from app.config import settings

celery_app = Celery(
    "gistam",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.notification_tasks"]
)

celery_app.conf.update(
    broker_use_ssl={"ssl_cert_reqs": "none"},
    redis_backend_use_ssl={"ssl_cert_reqs": "none"},
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Africa/Lagos",      # Nigerian timezone
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,          # only ack after task completes
    worker_prefetch_multiplier=1, # process one task at a time per worker
    result_expires=3600,          # results expire after 1 hour
)