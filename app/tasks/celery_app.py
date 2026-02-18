from celery import Celery
from celery.schedules import crontab

from app.config.settings import get_settings

settings = get_settings()
celery_app = Celery(
    "mini_quant",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    timezone="UTC",
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
)


def _parse_cron(cron_expr: str) -> crontab:
    minute, hour, day_of_month, month_of_year, day_of_week = cron_expr.split(" ")
    return crontab(
        minute=minute,
        hour=hour,
        day_of_month=day_of_month,
        month_of_year=month_of_year,
        day_of_week=day_of_week,
    )


celery_app.conf.beat_schedule = {
    "daily-screening-run": {
        "task": "app.tasks.daily_pipeline.run_daily_pipeline_task",
        "schedule": _parse_cron(settings.run_schedule_cron),
    }
}
