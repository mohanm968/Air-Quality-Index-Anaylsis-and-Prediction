from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.models import PredictionRecord


def get_prediction_summary(database: Session) -> dict[str, object]:
	total, average, latest = database.execute(
		select(
			func.count(PredictionRecord.id),
			func.avg(PredictionRecord.predicted_aqi),
			func.max(PredictionRecord.created_at),
		)
	).one()
	return {
		"total_predictions": total,
		"average_aqi": float(average) if average is not None else None,
		"latest_prediction_at": latest,
	}
