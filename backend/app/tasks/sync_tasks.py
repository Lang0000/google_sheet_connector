import uuid
from sqlalchemy import select, func
from app.db.session import AsyncSessionLocal
from app.db.models import SheetConnection
from app.services.google_service import GoogleSheetsService
from app.services.sqlite_service import SQLiteService


async def sync_sheet_to_db(connection_id: uuid.UUID):
    """
    The core task that performs the data synchronization.
    """
    async with AsyncSessionLocal() as db:
        try:
            conn = await db.get(SheetConnection, connection_id)
            if not conn:
                return

            conn.sync_status = "SYNCING"
            conn.sync_error_message = None
            await db.commit()

            google_service = GoogleSheetsService()
            sqlite_service = SQLiteService()

            sheet_title, df = google_service.get_data_from_sheet(conn.google_sheet_id)

            db_name = f"{connection_id}.db"
            table_name = "data"

            local_db_path = sqlite_service.write_df_to_db(df, db_name, table_name)

            conn.sheet_title = sheet_title
            conn.local_db_path = str(local_db_path)
            conn.sync_status = "SUCCESS"
            conn.last_synced_at = func.now()

        except Exception as e:
            if 'conn' in locals() and conn is not None:
                conn.sync_status = "FAILED"
                conn.sync_error_message = str(e)[:500]
        finally:
            if 'conn' in locals() and conn is not None:
                await db.commit()