from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime, date

# --- Schedule Settings Schema ---
class ScheduleSettings(BaseModel):
    enabled: bool
    interval: int = Field(1, gt=0)
    unit: str

class ColumnInfo(BaseModel):
    name: str
    type: str

class InstalledWorksheetPage(BaseModel):
    id: int
    google_sheet_id: str
    sheet_title: str
    worksheet_id: int
    worksheet_title: str
    table_name: str
    columns: List[ColumnInfo]
    updated_at: datetime
    custom_name: Optional[str] = None
    update_schedule: Optional[ScheduleSettings] = None
    delete_at: Optional[date] = None

class UpdateSettingsRequest(BaseModel):
    custom_name: Optional[str] = None
    update_schedule: Optional[ScheduleSettings] = None
    delete_at: Optional[date] = None

class SheetInfo(BaseModel):
    id: str
    title: str

class SheetListResponse(BaseModel):
    sheets: List[SheetInfo]

class SheetStatus(BaseModel):
    id: str
    title: str
    is_installed: bool
    page: List[InstalledWorksheetPage] = []

class WorksheetDetail(BaseModel):
    id: int
    title: str
    columns: List[str]

class SheetDetailsResponse(BaseModel):
    id: str
    title: str
    worksheets: List[WorksheetDetail]

class InstallWorksheetRequest(BaseModel):
    google_sheet_id: str
    worksheet_id: int
    column_types: Dict[str, str]

class Token(BaseModel):
    access_token: str
    token_type: str

class AuthStatusResponse(BaseModel):
    is_setup: bool

class PasswordRequest(BaseModel):
    password: str