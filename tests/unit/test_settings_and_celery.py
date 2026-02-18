from app.config.settings import Settings
from app.tasks.celery_app import _parse_cron


def test_settings_builds_urls() -> None:
    settings = Settings(
        POSTGRES_USER="user1",
        POSTGRES_PASSWORD="pass1",
        POSTGRES_HOST="db.local",
        POSTGRES_PORT=6543,
        POSTGRES_DB="miniq",
        REDIS_HOST="redis.local",
        REDIS_PORT=6380,
        REDIS_DB=2,
    )

    assert settings.database_url == "postgresql+psycopg://user1:pass1@db.local:6543/miniq"
    assert settings.celery_broker_url == "redis://redis.local:6380/2"
    assert settings.celery_result_backend == settings.celery_broker_url


def test_parse_cron_maps_fields_correctly() -> None:
    schedule = _parse_cron("15 9 * * 1-5")
    assert str(schedule._orig_minute) == "15"
    assert str(schedule._orig_hour) == "9"
    assert str(schedule._orig_day_of_month) == "*"
    assert str(schedule._orig_month_of_year) == "*"
    assert str(schedule._orig_day_of_week) == "1-5"
