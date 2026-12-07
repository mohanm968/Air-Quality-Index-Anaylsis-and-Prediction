from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import PredictionRecord
from app.schemas.response_schema import PredictionResponse

router = APIRouter(prefix="/api/v1/history", tags=["history"])


@router.get("", response_model=list[PredictionResponse])
def prediction_history(
	limit: int = Query(default=50, ge=1, le=100),
	database: Session = Depends(get_db),
) -> list[PredictionRecord]:
	statement = (
		select(PredictionRecord)
		.order_by(PredictionRecord.created_at.desc(), PredictionRecord.id.desc())
		.limit(limit)
	)
	return list(database.scalars(statement).all())
