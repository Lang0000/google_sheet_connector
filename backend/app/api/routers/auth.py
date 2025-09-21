from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.db.models import SystemSetting
from app.api import schemas
from app.core.security import create_access_token, verify_password, get_password_hash, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

PASSWORD_KEY = "admin_password_hash"


@router.get("/status", response_model=schemas.AuthStatusResponse)
async def get_auth_status(db: AsyncSession = Depends(get_db)):
    """Checks if a password is set in the system."""
    result = await db.execute(select(SystemSetting).where(SystemSetting.key == PASSWORD_KEY))
    password_hash = result.scalars().first()
    return {"is_setup": password_hash is not None}


@router.post("/setup", response_model=schemas.Token)
async def setup_password(request: schemas.PasswordRequest, db: AsyncSession = Depends(get_db)):
    """
    Sets the password if it is not already set, and returns an access token immediately.
    """
    status_response = await get_auth_status(db)
    if status_response["is_setup"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password has already been set."
        )

    hashed_password = get_password_hash(request.password)
    new_setting = SystemSetting(key=PASSWORD_KEY, value=hashed_password)
    db.add(new_setting)
    await db.commit()

    access_token = create_access_token(data={"sub": "admin"})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/login", response_model=schemas.Token)
async def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: AsyncSession = Depends(get_db)
):
    """Checks the password and returns an access token."""
    result = await db.execute(select(SystemSetting).where(SystemSetting.key == PASSWORD_KEY))
    setting = result.scalars().first()

    if not setting or not verify_password(form_data.password, setting.value):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": "admin"})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/verify")
async def verify_token(current_user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """
    Verifies if the token is valid and if the password exists in the database.
    If the token is valid but there is no password in the DB, the session is invalid.
    """
    status_response = await get_auth_status(db)
    if not status_response["is_setup"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Password not set, session is invalid."
        )
    return {"status": "ok", "user": current_user}