from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import PredictionRecord
from app.schemas.prediction_schema import PredictionRequest
from app.schemas.response_schema import PredictionResponse
from app.services.prediction_service import ModelNotLoadedError, predict_aqi

router = APIRouter(prefix="/api/v1/predictions", tags=["predictions"])


@router.post("", response_model=PredictionResponse, status_code=status.HTTP_201_CREATED)
def create_prediction(
	payload: PredictionRequest,
	request: Request,
	database: Session = Depends(get_db),
) -> PredictionRecord:
	try:
		predicted_aqi, category = predict_aqi(request.app.state.model, payload.features)
	except ModelNotLoadedError as error:
		raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(error)) from error
	except ValueError as error:
		raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error

	record = PredictionRecord(
		location=payload.location,
		features=payload.features,
		predicted_aqi=predicted_aqi,
		category=category,
	)
	database.add(record)
	database.commit()
	database.refresh(record)
	return record
