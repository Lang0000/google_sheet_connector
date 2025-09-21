from sqlalchemy import Column, String, JSON, DateTime, func, Integer, UniqueConstraint, Date, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class ManagedSheet(Base):
    __tablename__ = "managed_sheets"

    id = Column(Integer, primary_key=True)
    google_sheet_id = Column(String, nullable=False, index=True)
    sheet_title = Column(String, nullable=False)
    worksheet_id = Column(Integer, nullable=False)
    worksheet_title = Column(String, nullable=False)
    table_name = Column(String, nullable=False, unique=True)
    columns = Column(JSON, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    custom_name = Column(String, nullable=True)
    update_schedule = Column(JSON, nullable=True)
    delete_at = Column(Date, nullable=True)

    __table_args__ = (
        UniqueConstraint('google_sheet_id', 'worksheet_id', name='_sheet_worksheet_uc'),
    )

class SystemSetting(Base):
    """Model for storing system settings, such as the password hash."""
    __tablename__ = "system_settings"

    key = Column(String, primary_key=True)
    value = Column(Text, nullable=False)