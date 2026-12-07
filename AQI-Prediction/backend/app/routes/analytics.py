from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.response_schema import AnalyticsResponse
from app.services.analytics_service import get_prediction_summary

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsResponse)
def prediction_summary(database: Session = Depends(get_db)) -> dict[str, object]:
	return get_prediction_summary(database)
