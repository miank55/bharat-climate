"""Central source and model status registry."""

from pathlib import Path
from typing import Any


def get_source_status() -> dict[str, Any]:
    """Describe availability and provenance of climate data sources."""
    temperature_parquet = Path(r"D:\Projects\Projects\processed\temperature\india_temperature_1951_2024.parquet")
    synthetic_imd = Path("data/processed/imd_climate_data.json")
    synthetic_ndvi = Path("data/processed/ndvi_data.json")
    enso = Path("data/enso_oni.csv")

    return {
        "sources": {
            "imd_temperature_observations": {
                "status": "available" if temperature_parquet.is_file() else "unavailable",
                "data_type": "observed_historical",
                "source": "IMD gridded temperature dataset described in Kaggle dataset metadata",
                "path": str(temperature_parquet),
            },
            "imd_synthetic_demo": {
                "status": "available" if synthetic_imd.is_file() else "not_generated",
                "data_type": "synthetic_demo",
                "authoritative": False,
                "warning": "Synthetic demonstration data; not an IMD observation.",
            },
            "ndvi_synthetic_demo": {
                "status": "available" if synthetic_ndvi.is_file() else "not_generated",
                "data_type": "synthetic_demo",
                "authoritative": False,
                "warning": "Synthetic demonstration data; not an ISRO or NASA observation.",
            },
            "enso_oni": {
                "status": "configured" if enso.is_file() else "unavailable",
                "data_type": "observed_file" if enso.is_file() else "unavailable",
                "source": "Local ENSO ONI CSV",
                "path": str(enso),
            },
        },
        "limitations": [
            "No live IMD, ISRO or NASA adapter is confirmed in this repository.",
            "Synthetic values must not be presented as observations or forecasts.",
            "DIP confidence is image-analysis output, not verified disaster probability.",
        ],
    }
