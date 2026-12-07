from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PredictionResponse(BaseModel):
	model_config = ConfigDict(from_attributes=True)

	id: int
	created_at: datetime
	location: str | None
	features: dict[str, float]
	predicted_aqi: float
	category: str


class AnalyticsResponse(BaseModel):
	total_predictions: int
	average_aqi: float | None
	latest_prediction_at: datetime | None


class HealthResponse(BaseModel):
	status: str
	model_loaded: bool
	database: str
