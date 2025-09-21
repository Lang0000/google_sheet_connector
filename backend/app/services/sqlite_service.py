import pandas as pd
from sqlalchemy import create_engine
from pathlib import Path
from app.core.config import settings

class SQLiteService:
    def __init__(self, base_directory: Path = settings.BASE_DIR):
        self.base_directory = base_directory
        self.base_directory.mkdir(parents=True, exist_ok=True)

    def write_df_to_db(self, df: pd.DataFrame, db_name: str, table_name: str) -> Path:
        db_path = self.base_directory / db_name
        sanitized_table_name = "".join(filter(str.isalnum, table_name.replace(' ', '_')))
        engine = None
        try:
            engine = create_engine(f"sqlite:///{db_path}")
            df.to_sql(sanitized_table_name, con=engine, if_exists='replace', index=False)
            return db_path
        except Exception:
            raise IOError(f"Could not write to database file {db_name}.")
        finally:
            if engine:
                engine.dispose()