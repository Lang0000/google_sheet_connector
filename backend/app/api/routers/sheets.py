from fastapi import APIRouter, Depends, HTTPException
from app.services.google_service import GoogleSheetsService
from app.api import schemas

router = APIRouter()

def get_google_service():
    """Dependency to get an instance of GoogleSheetsService."""
    return GoogleSheetsService()

@router.get("/sheets", response_model=schemas.SheetListResponse, tags=["Sheets"])
async def list_available_sheets(
    google_service: GoogleSheetsService = Depends(get_google_service)
):
    """
    Returns a list of all Google Sheets available to the service account.
    For each sheet, access must be granted to the service account's email (at least 'Viewer' permissions).
    """
    try:
        sheets = google_service.get_all_spreadsheets()
        return {"sheets": sheets}
    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="An unexpected error occurred while fetching sheets.")