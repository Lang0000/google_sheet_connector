import json
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.api import schemas
from app.services.google_service import GoogleSheetsService
from app.services.database_service import DatabaseService, run_install_task, sanitize_table_name
from app.db.models import ManagedSheet
from app.services.scheduler_service import schedule_sync_job, schedule_delete_job, remove_all_jobs_for_sheet

router = APIRouter(prefix="/databases", tags=["Databases"])


@router.get("", response_model=list[schemas.SheetStatus])
async def list_available_sheets_status(db: AsyncSession = Depends(get_db)):
    try:
        google_service = GoogleSheetsService()
        db_service = DatabaseService(db)
        all_google_sheets = google_service.get_all_spreadsheets()
        installed_sheets = await db_service.get_installed_sheets()

        response_list = []
        for gs in all_google_sheets:
            status = schemas.SheetStatus(id=gs['id'], title=gs['title'], is_installed=False, page=[])
            for sheet in installed_sheets:
                if sheet.google_sheet_id == gs['id']:
                    status.is_installed = True
                    columns_data = json.loads(sheet.columns) if isinstance(sheet.columns, str) else sheet.columns
                    columns_info = [schemas.ColumnInfo(name=k, type=v) for k, v in columns_data.items()]
                    page_info = schemas.InstalledWorksheetPage(
                        id=sheet.id, google_sheet_id=sheet.google_sheet_id, sheet_title=sheet.sheet_title,
                        worksheet_id=sheet.worksheet_id, worksheet_title=sheet.worksheet_title,
                        table_name=sheet.table_name, columns=columns_info, updated_at=sheet.updated_at,
                        custom_name=sheet.custom_name, update_schedule=sheet.update_schedule, delete_at=sheet.delete_at
                    )
                    status.page.append(page_info)
            response_list.append(status)
        return response_list
    except Exception:
        raise HTTPException(status_code=500, detail="Could not fetch sheet statuses.")


@router.get("/installed", response_model=list[schemas.InstalledWorksheetPage])
async def list_installed_sheets(db: AsyncSession = Depends(get_db)):
    try:
        db_service = DatabaseService(db)
        installed_sheets = await db_service.get_installed_sheets()
        response_data = []
        for sheet in installed_sheets:
            columns_data = json.loads(sheet.columns) if isinstance(sheet.columns, str) else sheet.columns
            columns_info = [schemas.ColumnInfo(name=k, type=v) for k, v in columns_data.items()]
            sheet_info = schemas.InstalledWorksheetPage(
                id=sheet.id, google_sheet_id=sheet.google_sheet_id, sheet_title=sheet.sheet_title,
                worksheet_id=sheet.worksheet_id, worksheet_title=sheet.worksheet_title,
                table_name=sheet.table_name, columns=columns_info, updated_at=sheet.updated_at,
                custom_name=sheet.custom_name, update_schedule=sheet.update_schedule, delete_at=sheet.delete_at
            )
            response_data.append(sheet_info)
        return response_data
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to fetch installed sheets.")


@router.get("/{google_sheet_id}", response_model=schemas.SheetDetailsResponse)
def get_sheet_details(google_sheet_id: str):
    try:
        service = GoogleSheetsService()
        title, worksheets = service.get_sheet_details(google_sheet_id)
        return schemas.SheetDetailsResponse(id=google_sheet_id, title=title, worksheets=worksheets)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.post("", status_code=202)
async def install_worksheet(request: schemas.InstallWorksheetRequest, background_tasks: BackgroundTasks):
    def task():
        try:
            google_service = GoogleSheetsService()
            sheet_title, worksheet_title, df = google_service.get_worksheet_data(request.google_sheet_id,
                                                                                 request.worksheet_id)

            base_name = sanitize_table_name(worksheet_title)
            table_name = f"{base_name}_{request.worksheet_id}"

            sheet_model = ManagedSheet(
                google_sheet_id=request.google_sheet_id, sheet_title=sheet_title,
                worksheet_id=request.worksheet_id, worksheet_title=worksheet_title,
                table_name=table_name, columns=json.dumps(request.column_types)
            )
            import asyncio
            asyncio.run(run_install_task(sheet_model, df))
        except Exception:
            # Task failure is handled internally, no need to raise HTTP exception
            pass

    background_tasks.add_task(task)
    return {"message": "Install/update task started in the background."}


@router.patch("/{sheet_id}", status_code=200, response_model=schemas.InstalledWorksheetPage)
async def update_sheet_settings(sheet_id: int, settings: schemas.UpdateSettingsRequest,
                                db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ManagedSheet).where(ManagedSheet.id == sheet_id))
    sheet_to_update = result.scalars().first()
    if not sheet_to_update:
        raise HTTPException(status_code=404, detail=f"Sheet with id {sheet_id} not found.")

    db_service = DatabaseService(db)

    try:
        # Table renaming logic
        new_custom_name = settings.custom_name
        if new_custom_name and new_custom_name != sheet_to_update.custom_name:
            old_table_name = sheet_to_update.table_name
            new_sanitized_name = sanitize_table_name(new_custom_name)
            new_table_name = f"{new_sanitized_name}_{sheet_to_update.worksheet_id}"

            await db_service.rename_data_table(old_table_name, new_table_name)
            sheet_to_update.table_name = new_table_name

        sheet_to_update.custom_name = new_custom_name
        sheet_to_update.delete_at = settings.delete_at
        sheet_to_update.update_schedule = settings.update_schedule.model_dump() if settings.update_schedule else None

        await db.commit()
        await db.refresh(sheet_to_update)

        schedule_sync_job(sheet_to_update)
        schedule_delete_job(sheet_to_update)

        columns_data = json.loads(sheet_to_update.columns)
        columns_info = [schemas.ColumnInfo(name=k, type=v) for k, v in columns_data.items()]
        return schemas.InstalledWorksheetPage(
            id=sheet_to_update.id, google_sheet_id=sheet_to_update.google_sheet_id,
            sheet_title=sheet_to_update.sheet_title, worksheet_id=sheet_to_update.worksheet_id,
            worksheet_title=sheet_to_update.worksheet_title, table_name=sheet_to_update.table_name,
            columns=columns_info, updated_at=sheet_to_update.updated_at, custom_name=sheet_to_update.custom_name,
            update_schedule=sheet_to_update.update_schedule, delete_at=sheet_to_update.delete_at
        )
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to save settings.")


@router.delete("/{sheet_id}", status_code=204)
async def uninstall_sheet(sheet_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ManagedSheet).where(ManagedSheet.id == sheet_id))
    sheet_to_delete = result.scalars().first()
    if not sheet_to_delete:
        raise HTTPException(status_code=404, detail=f"Sheet with id {sheet_id} not found.")

    table_to_delete_name = sheet_to_delete.table_name

    try:
        remove_all_jobs_for_sheet(sheet_id)
        db_service = DatabaseService(db)
        await db_service.uninstall_worksheet(table_to_delete_name)
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to uninstall sheet completely.")