import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from predictions.temperature import TemperatureModelError, TemperaturePredictionService


def test_external_temperature_models_load() -> None:
    service = TemperaturePredictionService()
    status = service.status()
    assert status["available"] is True
    assert status["features"] == [
        "latitude",
        "longitude",
        "tmax_c",
        "tmin_c",
        "tmax_lag1",
        "tmin_lag1",
        "day_sin",
        "day_cos",
    ]


def test_temperature_prediction_returns_two_finite_values() -> None:
    service = TemperaturePredictionService()
    result = service.predict(
        target_date=date(2026, 1, 15),
        latitude=19.5,
        longitude=73.8,
        tmax_c=31.0,
        tmin_c=18.0,
        tmax_lag1=30.0,
        tmin_lag1=17.5,
    )
    assert 0.0 < result.tmax_c < 60.0
    assert -20.0 < result.tmin_c < 50.0


@pytest.mark.parametrize(
    "latitude,longitude",
    [(5.0, 73.0), (40.0, 73.0), (20.0, 65.0), (20.0, 100.0)],
)
def test_invalid_coordinates_are_rejected(latitude: float, longitude: float) -> None:
    service = TemperaturePredictionService()
    with pytest.raises(ValueError):
        service.predict(
            target_date=date(2026, 1, 15),
            latitude=latitude,
            longitude=longitude,
            tmax_c=31.0,
            tmin_c=18.0,
            tmax_lag1=30.0,
            tmin_lag1=17.5,
        )
