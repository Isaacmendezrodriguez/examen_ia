from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from src.config import SQLServerSettings


def create_sqlserver_engine(settings: SQLServerSettings | None = None) -> Engine:
    """Crea un engine SQLAlchemy para SQL Server sin hardcodear credenciales."""
    settings = settings or SQLServerSettings()
    return create_engine(settings.sqlalchemy_url(), fast_executemany=True)
