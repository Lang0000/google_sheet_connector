from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Manages the application settings."""
    # --- Security Secret Key ---
    SECRET_KEY: str

    # --- Environment Variables (can be kept for flexibility) ---
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    # --- Paths defined by the project structure ---
    # In the Docker container, the /app/data folder will be mounted from the host
    BASE_DIR: Path = Path("./data")

    @property
    def DATA_DB_PATH(self) -> Path:
        return self.BASE_DIR / "data.db"

    @property
    def METADATA_DB_PATH(self) -> Path:
        return self.BASE_DIR / "metadata.db"

    @property
    def GOOGLE_CREDENTIALS_PATH(self) -> Path:
        return self.BASE_DIR / "credentials/service_account.json"

    @property
    def METADATA_DB_URL(self) -> str:
        """URL for asynchronous connection to the metadata database."""
        return f"sqlite+aiosqlite:///{self.METADATA_DB_PATH.resolve()}"

    @property
    def DATA_DB_URL(self) -> str:
        """URL for synchronous connection to the data database."""
        return f"sqlite:///{self.DATA_DB_PATH.resolve()}"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()