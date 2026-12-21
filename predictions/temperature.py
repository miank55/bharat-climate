"""Experimental next-day temperature prediction using the Kaggle-trained models."""

import json
import math
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import joblib
import pandas as pd


DEFAULT_MODELS_DIR = Path(r"D:\Projects\Projects\models\temperature")
EXPECTED_FEATURES = [
    "latitude",
    "longitude",
    "tmax_c",
    "tmin_c",
    "tmax_lag1",
    "tmin_lag1",
    "day_sin",
    "day_cos",
]


class TemperatureModelError(RuntimeError):
    """Raised when the temperature model assets cannot be used safely."""


@dataclass(frozen=True)
class TemperaturePrediction:
    tmax_c: float
    tmin_c: float


class TemperaturePredictionService:
    """Load and use the two existing Kaggle temperature models."""

    def __init__(self, models_dir: str | Path | None = None) -> None:
        configured = models_dir or os.getenv("TEMPERATURE_MODELS_DIR")
        self.models_dir = Path(configured or DEFAULT_MODELS_DIR)
        self._tmax_model: Any | None = None
        self._tmin_model: Any | None = None
        self.metadata: dict[str, Any] | None = None
        self.load_error: str | None = None

    def load(self) -> None:
        if self._tmax_model is not None and self._tmin_model is not None:
            return

        try:
            metadata_path = self.models_dir / "model_metadata.json"
            if not metadata_path.is_file():
                raise TemperatureModelError(f"Missing model metadata: {metadata_path}")

            with metadata_path.open("r", encoding="utf-8") as handle:
                metadata = json.load(handle)

            features = metadata.get("features")
            if features != EXPECTED_FEATURES:
                raise TemperatureModelError(
                    f"Unexpected model feature order: {features!r}; "
                    f"expected {EXPECTED_FEATURES!r}"
                )

            tmax_path = self.models_dir / "tmax_model.pkl"
            tmin_path = self.models_dir / "tmin_model.pkl"
            if not tmax_path.is_file() or not tmin_path.is_file():
                raise TemperatureModelError(
                    f"Missing Tmax/Tmin model files in {self.models_dir}"
                )

            tmax_model = joblib.load(tmax_path)
            tmin_model = joblib.load(tmin_path)

            for name, model in (("Tmax", tmax_model), ("Tmin", tmin_model)):
                n_features = getattr(model, "n_features_in_", None)
                feature_names = getattr(model, "feature_names_in_", None)
                if n_features != len(EXPECTED_FEATURES):
                    raise TemperatureModelError(
                        f"{name} model has {n_features} features; "
                        f"expected {len(EXPECTED_FEATURES)}"
                    )
                if feature_names is not None:
                    actual_names = [str(value) for value in feature_names.tolist()]
                    if actual_names != EXPECTED_FEATURES:
                        raise TemperatureModelError(
                            f"{name} model feature names do not match metadata"
                        )

            self._tmax_model = tmax_model
            self._tmin_model = tmin_model
            self.metadata = metadata
            self.load_error = None
        except Exception as exc:
            self.load_error = str(exc)
            raise

    def status(self) -> dict[str, Any]:
        try:
            self.load()
            return {
                "available": True,
                "models_dir": str(self.models_dir),
                "model_type": self.metadata.get("model_type") if self.metadata else None,
                "forecast_horizon": self.metadata.get("forecast_horizon") if self.metadata else None,
                "features": EXPECTED_FEATURES,
                "experimental": True,
            }
        except Exception as exc:
            return {
                "available": False,
                "models_dir": str(self.models_dir),
                "error": str(exc),
                "experimental": True,
            }

    def predict(
        self,
        target_date: date,
        latitude: float,
        longitude: float,
        tmax_c: float,
        tmin_c: float,
        tmax_lag1: float,
        tmin_lag1: float,
    ) -> TemperaturePrediction:
        self.load()

        values = {
            "latitude": latitude,
            "longitude": longitude,
            "tmax_c": tmax_c,
            "tmin_c": tmin_c,
            "tmax_lag1": tmax_lag1,
            "tmin_lag1": tmin_lag1,
        }
        for name, value in values.items():
            if isinstance(value, bool) or not math.isfinite(float(value)):
                raise ValueError(f"{name} must be a finite number")

        if not 6.0 <= latitude <= 38.0:
            raise ValueError("latitude must be within the Indian temperature-grid region")
        if not 66.0 <= longitude <= 99.0:
            raise ValueError("longitude must be within the Indian temperature-grid region")
        if tmin_c > tmax_c:
            raise ValueError("tmin_c must be less than or equal to tmax_c")
        if tmin_lag1 > tmax_lag1:
            raise ValueError("tmin_lag1 must be less than or equal to tmax_lag1")

        day_of_year = target_date.timetuple().tm_yday
        angle = 2.0 * math.pi * day_of_year / 365.0
        features = pd.DataFrame([{
            "latitude": latitude,
            "longitude": longitude,
            "tmax_c": tmax_c,
            "tmin_c": tmin_c,
            "tmax_lag1": tmax_lag1,
            "tmin_lag1": tmin_lag1,
            "day_sin": math.sin(angle),
            "day_cos": math.cos(angle),
        }], columns=EXPECTED_FEATURES)

        tmax = float(self._tmax_model.predict(features)[0])
        tmin = float(self._tmin_model.predict(features)[0])
        if not math.isfinite(tmax) or not math.isfinite(tmin):
            raise TemperatureModelError("Models returned a non-finite prediction")

        return TemperaturePrediction(tmax_c=tmax, tmin_c=tmin)
