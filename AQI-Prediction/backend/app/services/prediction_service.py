import math
from pathlib import Path
from typing import Any

import joblib
import pandas as pd


class ModelNotLoadedError(RuntimeError):
	pass


def load_model(model_path: Path) -> Any | None:
	if not model_path.is_file():
		return None
	return joblib.load(model_path)


def predict_aqi(model: Any, features: dict[str, float]) -> tuple[float, str]:
	if model is None:
		raise ModelNotLoadedError("The AQI prediction model is not loaded.")
	if not features or not all(math.isfinite(value) for value in features.values()):
		raise ValueError("Features must contain finite numeric values.")

	expected_features = getattr(model, "feature_names_in_", None)
	if expected_features is not None:
		missing_features = [name for name in expected_features if name not in features]
		if missing_features:
			raise ValueError(f"Missing required model features: {', '.join(missing_features)}")
		model_features = list(expected_features)
	else:
		model_features = list(features)

	input_frame = pd.DataFrame(
		[{name: features[name] for name in model_features}],
		columns=model_features,
	)
	prediction = float(model.predict(input_frame)[0])
	if not math.isfinite(prediction):
		raise ValueError("The model returned a non-finite AQI value.")

	if prediction <= 50:
		category = "Good"
	elif prediction <= 100:
		category = "Moderate"
	elif prediction <= 150:
		category = "Unhealthy for Sensitive Groups"
	elif prediction <= 200:
		category = "Unhealthy"
	elif prediction <= 300:
		category = "Very Unhealthy"
	else:
		category = "Hazardous"

	return prediction, category
