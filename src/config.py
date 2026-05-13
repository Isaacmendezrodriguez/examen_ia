from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote_plus

import os

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    def load_dotenv(*_args, **_kwargs) -> bool:
        return False


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"

RAW_DATASET_PATH = DATA_RAW_DIR / "dataset_pacientes.csv"
PROCESSED_DATASET_PATH = DATA_PROCESSED_DIR / "dataset_limpio.csv"
MODEL_PATH = MODELS_DIR / "modelo_random_forest.joblib"
FEATURES_PATH = MODELS_DIR / "features.joblib"
METRICS_PATH = REPORTS_DIR / "metrics.json"
FEATURE_IMPORTANCE_CSV_PATH = REPORTS_DIR / "feature_importance.csv"
FEATURE_IMPORTANCE_PNG_PATH = REPORTS_DIR / "feature_importance.png"


load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class SQLServerSettings:
    host: str = os.getenv("SQLSERVER_HOST", "localhost")
    port: str = os.getenv("SQLSERVER_PORT", "1433")
    database: str = os.getenv("SQLSERVER_DATABASE", "SistemaAlertaIA")
    user: str = os.getenv("SQLSERVER_USER", "")
    password: str = os.getenv("SQLSERVER_PASSWORD", "")
    driver: str = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 17 for SQL Server")

    def sqlalchemy_url(self) -> str:
        server = f"{self.host},{self.port}" if self.port else self.host

        if self.user and self.password:
            connection = (
                f"DRIVER={{{self.driver}}};"
                f"SERVER={server};"
                f"DATABASE={self.database};"
                f"UID={self.user};"
                f"PWD={self.password};"
                "TrustServerCertificate=yes;"
            )
        else:
            connection = (
                f"DRIVER={{{self.driver}}};"
                f"SERVER={server};"
                f"DATABASE={self.database};"
                "Trusted_Connection=yes;"
                "TrustServerCertificate=yes;"
            )

        return f"mssql+pyodbc:///?odbc_connect={quote_plus(connection)}"


def ensure_project_directories() -> None:
    for directory in (DATA_RAW_DIR, DATA_PROCESSED_DIR, MODELS_DIR, REPORTS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
