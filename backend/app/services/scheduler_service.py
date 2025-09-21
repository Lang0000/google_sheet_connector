from datetime import datetime, time, date
import pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
from app.core.config import settings
from app.db.models import ManagedSheet
from app.tasks.scheduled_tasks import run_sync_by_id, run_delete_by_id

sync_db_url = settings.METADATA_DB_URL.replace("+aiosqlite", "")

jobstores = {
    'default': SQLAlchemyJobStore(url=sync_db_url)
}
scheduler = AsyncIOScheduler(jobstores=jobstores, timezone="Europe/Kiev")


def schedule_sync_job(sheet: ManagedSheet):
    job_id = f"sync_{sheet.id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

    schedule = sheet.update_schedule
    if schedule and schedule.get("enabled"):
        try:
            trigger = IntervalTrigger(**{schedule["unit"]: schedule["interval"]})
            scheduler.add_job(
                run_sync_by_id, trigger=trigger, args=[sheet.id], id=job_id,
                name=f"Sync for {sheet.custom_name or sheet.worksheet_title}",
                replace_existing=True, misfire_grace_time=3600
            )
        except Exception:
            pass


def schedule_delete_job(sheet: ManagedSheet):
    job_id = f"delete_{sheet.id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

    if sheet.delete_at:
        tz = pytz.timezone("Europe/Kiev")
        today_in_tz = datetime.now(tz).date()
        if sheet.delete_at <= today_in_tz:
            scheduler.add_job(
                run_delete_by_id, trigger=DateTrigger(run_date=datetime.now(tz)),
                args=[sheet.id], id=job_id, name=f"Immediate Delete for {sheet.custom_name or sheet.worksheet_title}"
            )
            return

        run_date = datetime.combine(sheet.delete_at, time.max, tzinfo=tz)
        scheduler.add_job(
            run_delete_by_id, trigger=DateTrigger(run_date=run_date),
            args=[sheet.id], id=job_id, name=f"Delete for {sheet.custom_name or sheet.worksheet_title}",
            replace_existing=True, misfire_grace_time=86400
        )


def remove_all_jobs_for_sheet(sheet_id: int):
    sync_job_id = f"sync_{sheet_id}"
    delete_job_id = f"delete_{sheet_id}"
    try:
        if scheduler.get_job(sync_job_id):
            scheduler.remove_job(sync_job_id)
        if scheduler.get_job(delete_job_id):
            scheduler.remove_job(delete_job_id)
    except Exception:
        pass