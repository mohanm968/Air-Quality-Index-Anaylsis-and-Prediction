import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent
load_dotenv(BACKEND_DIR / ".env")


def _resolve_model_path() -> Path:
	configured_path = Path(
		os.getenv("MODEL_PATH", "../ml/models/aqi_model.joblib")
	).expanduser()
	if configured_path.is_absolute():
		return configured_path
	return (BACKEND_DIR / configured_path).resolve()


def _default_database_url() -> str:
	database_path = (BACKEND_DIR / "aqi.db").as_posix()
	return f"sqlite:///{database_path}"


APP_NAME = os.getenv("APP_NAME", "AQI Prediction API")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
DATABASE_URL = os.getenv("DATABASE_URL", _default_database_url())
MODEL_PATH = _resolve_model_path()
FRONTEND_ORIGINS = [
	origin.strip()
	for origin in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173").split(",")
	if origin.strip()
]
