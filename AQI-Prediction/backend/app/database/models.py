from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, Integer, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class PredictionRecord(Base):
	__tablename__ = "predictions"

	id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
	created_at: Mapped[datetime] = mapped_column(
		DateTime(timezone=True), server_default=func.now(), nullable=False
	)
	location: Mapped[str | None] = mapped_column(String(120), nullable=True)
	features: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
	predicted_aqi: Mapped[float] = mapped_column(Float, nullable=False)
	category: Mapped[str] = mapped_column(String(40), nullable=False)
