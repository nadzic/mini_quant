from __future__ import annotations

from datetime import date

from celery.utils.log import get_task_logger

from app.config.settings import get_settings
from app.db.session import SessionLocal
from app.notifications.telegram import send_message
from app.services.pipeline import run_pipeline
from app.tasks.celery_app import celery_app
from app.tasks.ingestion import ingest_daily_snapshots_task

settings = get_settings()
logger = get_task_logger(__name__)


@celery_app.task(name="app.tasks.daily_pipeline.run_daily_pipeline_task")
def run_daily_pipeline_task(as_of_date_iso: str | None = None) -> dict[str, str | int]:
    as_of_date = date.fromisoformat(as_of_date_iso) if as_of_date_iso else date.today()
    ingest_daily_snapshots_task(as_of_date.isoformat())

    db = SessionLocal()
    try:
        run = run_pipeline(db=db, as_of_date=as_of_date, top_n=settings.default_top_n)
        sent = send_message(db=db, run=run)
        db.commit()
        logger.info("Daily pipeline complete for %s", as_of_date.isoformat())
        return {
            "as_of_date": as_of_date.isoformat(),
            "signal_run_id": run.id,
            "telegram_sent": int(sent),
        }
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    result = run_daily_pipeline_task()
    print(result)
