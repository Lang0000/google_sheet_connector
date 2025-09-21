import shutil
import json
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.core.config import settings

router = APIRouter(prefix="/credentials", tags=["Credentials"])


@router.post("/upload")
async def upload_service_account_key(file: UploadFile = File(...)):
    """
    Uploads and saves the service_account.json file.
    """
    if file.content_type != "application/json":
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a JSON file.")

    try:
        settings.GOOGLE_CREDENTIALS_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(settings.GOOGLE_CREDENTIALS_PATH, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {
            "message": "Service account key uploaded successfully.",
            "filename": file.filename,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {e}")
    finally:
        await file.close()


@router.get("/email")
async def get_service_account_email():
    """
    Reads the client email from the credentials.json file.
    """
    credentials_path = settings.GOOGLE_CREDENTIALS_PATH
    if not credentials_path.exists():
        return {"email": None}

    try:
        with open(credentials_path, "r") as f:
            credentials = json.load(f)

        email = credentials.get("client_email")
        if not email:
            raise HTTPException(status_code=404, detail="The 'client_email' field was not found in the file.")

        return {"email": email}
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Failed to read the credentials JSON file.")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error.")