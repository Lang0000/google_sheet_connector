import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine, text, select
from sqlalchemy.ext.asyncio import AsyncSession
import re

from app.core.config import settings
from app.db.models import ManagedSheet
from app.db.session import AsyncSessionLocal


def sanitize_table_name(name: str) -> str:
    """Cleans a name for safe use as an SQL table name."""
    if not name:
        name = "untitled"
    name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    name = re.sub(r'_+', '_', name)
    return name.strip('_')


class DatabaseService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.sync_data_engine = create_engine(settings.DATA_DB_URL)

    async def get_installed_sheets(self) -> list[ManagedSheet]:
        result = await self.db.execute(select(ManagedSheet))
        return result.scalars().all()

    async def install_worksheet(self, sheet_model: ManagedSheet, df: pd.DataFrame):
        table_name = sheet_model.table_name
        try:
            df.to_sql(table_name, self.sync_data_engine, if_exists='replace', index=False)

            query = await self.db.execute(select(ManagedSheet).where(
                ManagedSheet.google_sheet_id == sheet_model.google_sheet_id,
                ManagedSheet.worksheet_id == sheet_model.worksheet_id
            ))
            existing_sheet = query.scalars().first()

            if existing_sheet:
                existing_sheet.columns = sheet_model.columns
                existing_sheet.sheet_title = sheet_model.sheet_title
                existing_sheet.worksheet_title = sheet_model.worksheet_title
                existing_sheet.updated_at = datetime.utcnow()
                await self.db.commit()
                await self.db.refresh(existing_sheet)
            else:
                self.db.add(sheet_model)
                await self.db.commit()
                await self.db.refresh(sheet_model)
        except Exception:
            await self.db.rollback()
            raise
        finally:
            self.sync_data_engine.dispose()

    async def rename_data_table(self, old_name: str, new_name: str):
        """Renames a table in data.db."""
        try:
            with self.sync_data_engine.connect() as connection:
                trans = connection.begin()
                connection.execute(text(f'ALTER TABLE "{old_name}" RENAME TO "{new_name}"'))
                trans.commit()
        except Exception:
            raise

    async def uninstall_worksheet(self, table_name: str):
        try:
            with self.sync_data_engine.connect() as connection:
                trans = connection.begin()
                connection.execute(text(f'DROP TABLE IF EXISTS "{table_name}"'))
                trans.commit()
        except Exception:
            pass
        finally:
            self.sync_data_engine.dispose()

        result = await self.db.execute(select(ManagedSheet).where(ManagedSheet.table_name == table_name))
        sheet_to_delete = result.scalars().first()
        if sheet_to_delete:
            await self.db.delete(sheet_to_delete)
            await self.db.commit()


async def run_install_task(sheet_model: ManagedSheet, df: pd.DataFrame):
    async with AsyncSessionLocal() as session:
        db_service = DatabaseService(session)
        await db_service.install_worksheet(sheet_model, df)