from sqlalchemy.future import select

from app.db.session import AsyncSessionLocal
from app.db.models import ManagedSheet
from app.services.database_service import DatabaseService, run_install_task
from app.services.google_service import GoogleSheetsService


async def run_sync_by_id(sheet_id: int):
    """Synchronization task called by the scheduler."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(ManagedSheet).where(ManagedSheet.id == sheet_id))
        sheet = result.scalars().first()

        if not sheet:
            from app.services.scheduler_service import remove_all_jobs_for_sheet
            remove_all_jobs_for_sheet(sheet_id)
            return

        try:
            google_service = GoogleSheetsService()
            _, _, df = google_service.get_worksheet_data(sheet.google_sheet_id, sheet.worksheet_id)
            await run_install_task(sheet, df)
        except Exception:
            pass


async def run_delete_by_id(sheet_id: int):
    """Deletion task called by the scheduler."""
    async with AsyncSessionLocal() as session:
        db_service = DatabaseService(session)
        result = await session.execute(select(ManagedSheet).where(ManagedSheet.id == sheet_id))
        sheet = result.scalars().first()

        if not sheet:
            return

        try:
            await db_service.uninstall_worksheet(sheet.table_name)
            from app.services.scheduler_service import remove_all_jobs_for_sheet
            remove_all_jobs_for_sheet(sheet_id)
        except Exception:
            pass