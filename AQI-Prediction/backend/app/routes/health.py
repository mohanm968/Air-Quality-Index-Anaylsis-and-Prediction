from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.response_schema import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check(
	request: Request,
	database: Session = Depends(get_db),
) -> HealthResponse:
	database.execute(text("SELECT 1"))
	return HealthResponse(
		status="ok",
		model_loaded=request.app.state.model is not None,
		database="connected",
	)
