from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.logging_config import configure_logging
from app.db.session import init_db
from app.api.routers import databases, sheets, credentials, auth
from app.core.security import get_current_user
from app.services.scheduler_service import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()

    settings.BASE_DIR.mkdir(parents=True, exist_ok=True)
    (settings.BASE_DIR / "credentials").mkdir(exist_ok=True)

    await init_db()
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(
    title="Google Sheets to DB Connector",
    description="API for downloading Google Sheets into a local SQLite database.",
    version="3.0.0",
    lifespan=lifespan
)

app.include_router(
    databases.router,
    prefix="/api",
    dependencies=[Depends(get_current_user)]
)
app.include_router(
    sheets.router,
    prefix="/api",
    dependencies=[Depends(get_current_user)]
)
app.include_router(
    credentials.router,
    prefix="/api",
    dependencies=[Depends(get_current_user)]
)

app.include_router(auth.router, prefix="/api")

@app.get("/", tags=["Health Check"])
async def root():
    return {"status": "ok"}