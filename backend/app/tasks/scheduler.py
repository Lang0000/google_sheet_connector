import uuid
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.base import JobLookupError
from app.tasks.sync_tasks import sync_sheet_to_db

scheduler = AsyncIOScheduler()

def add_sync_job(sched: AsyncIOScheduler, conn_id: uuid.UUID, cron_schedule: str):
    job_id = str(conn_id)
    try:
        trigger = CronTrigger.from_crontab(cron_schedule)
        sched.add_job(
            sync_sheet_to_db,
            trigger=trigger,
            args=[conn_id],
            id=job_id,
            name=f"Sync for {job_id}",
            replace_existing=True,
            misfire_grace_time=3600
        )
    except Exception:
        raise ValueError(f"Invalid cron schedule format: {cron_schedule}")

def remove_sync_job(sched: AsyncIOScheduler, job_id: str):
    try:
        sched.remove_job(job_id)
    except JobLookupError:
        pass