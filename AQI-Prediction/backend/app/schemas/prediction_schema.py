from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
	features: dict[str, float] = Field(min_length=1)
	location: str | None = Field(default=None, max_length=120)
