"""
Download and cache Indian Meteorological Department (IMD) climate data.

Data sources:
- IMD Public Data Portal (FTP)
- Rainfall data
- Temperature data
- Historical disaster events
"""

import logging
import json
import csv
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

logger = logging.getLogger(__name__)

DATA_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def generate_synthetic_imd_data() -> dict:
    """Generate synthetic IMD-like climate data for Indian states/cities.
    
    Returns:
        Dictionary with state-city-wise temperature, rainfall, and hazard data.
    """
    logger.info("Generating synthetic IMD climate data...")
    
    data = {
        "generated_at": datetime.now().isoformat(),
        "data_source": "Synthetic IMD-like data for demo",
        "data_type": "synthetic_demo",
        "authoritative": False,
        "warning": "Synthetic demonstration data; not an IMD observation.",
        "states": {}
    }
    
    # Sample state data structure
    state_cities_data = {
        "Maharashtra": {
            "Mumbai": {
                "temperature_mean": 28.5,
                "temperature_max": 34.2,
                "temperature_min": 22.1,
                "rainfall_mm": 2243,
                "heatwave_days": 45,
                "flood_risk": 0.7,
                "cyclone_risk": 0.6
            },
            "Pune": {
                "temperature_mean": 23.8,
                "temperature_max": 32.1,
                "temperature_min": 15.4,
                "rainfall_mm": 1893,
                "heatwave_days": 30,
                "flood_risk": 0.3,
                "cyclone_risk": 0.2
            }
        },
        "Tamil Nadu": {
            "Chennai": {
                "temperature_mean": 28.9,
                "temperature_max": 35.1,
                "temperature_min": 22.8,
                "rainfall_mm": 1401,
                "heatwave_days": 60,
                "flood_risk": 0.5,
                "cyclone_risk": 0.8
            },
            "Coimbatore": {
                "temperature_mean": 24.5,
                "temperature_max": 32.8,
                "temperature_min": 16.2,
                "rainfall_mm": 2199,
                "heatwave_days": 35,
                "flood_risk": 0.3,
                "cyclone_risk": 0.1
            }
        },
        "Uttar Pradesh": {
            "Lucknow": {
                "temperature_mean": 25.8,
                "temperature_max": 40.5,
                "temperature_min": 11.0,
                "rainfall_mm": 1096,
                "heatwave_days": 80,
                "flood_risk": 0.4,
                "cyclone_risk": 0.1
            },
            "Varanasi": {
                "temperature_mean": 26.2,
                "temperature_max": 41.2,
                "temperature_min": 10.8,
                "rainfall_mm": 1141,
                "heatwave_days": 85,
                "flood_risk": 0.6,
                "cyclone_risk": 0.0
            }
        },
        "Karnataka": {
            "Bengaluru": {
                "temperature_mean": 23.5,
                "temperature_max": 31.2,
                "temperature_min": 15.8,
                "rainfall_mm": 931,
                "heatwave_days": 25,
                "flood_risk": 0.2,
                "cyclone_risk": 0.1
            },
            "Mysuru": {
                "temperature_mean": 22.8,
                "temperature_max": 30.5,
                "temperature_min": 15.1,
                "rainfall_mm": 735,
                "heatwave_days": 20,
                "flood_risk": 0.1,
                "cyclone_risk": 0.0
            }
        },
        "Bihar": {
            "Patna": {
                "temperature_mean": 25.5,
                "temperature_max": 40.8,
                "temperature_min": 10.2,
                "rainfall_mm": 1261,
                "heatwave_days": 75,
                "flood_risk": 0.8,
                "cyclone_risk": 0.0
            }
        },
        "Odisha": {
            "Bhubaneswar": {
                "temperature_mean": 27.1,
                "temperature_max": 37.8,
                "temperature_min": 16.4,
                "rainfall_mm": 1620,
                "heatwave_days": 50,
                "flood_risk": 0.7,
                "cyclone_risk": 0.9
            }
        }
    }
    
    data["states"] = state_cities_data
    return data


def generate_synthetic_ndvi_data() -> dict:
    """Generate synthetic vegetation index (NDVI) data by state/city.
    
    Returns:
        Dictionary with state-city-wise NDVI trends.
    """
    logger.info("Generating synthetic NDVI vegetation data...")
    
    return {
        "generated_at": datetime.now().isoformat(),
        "data_source": "Synthetic NDVI-like data",
        "data_type": "synthetic_demo",
        "authoritative": False,
        "warning": "Synthetic demonstration data; not ISRO/NASA vegetation observation.",
        "ndvi_by_month": {
            "Maharashtra": {
                "avg_ndvi": 0.45,
                "min_ndvi": 0.20,
                "max_ndvi": 0.70,
                "vegetation_stress": 0.35
            },
            "Tamil Nadu": {
                "avg_ndvi": 0.38,
                "min_ndvi": 0.15,
                "max_ndvi": 0.62,
                "vegetation_stress": 0.48
            },
            "Uttar Pradesh": {
                "avg_ndvi": 0.52,
                "min_ndvi": 0.25,
                "max_ndvi": 0.75,
                "vegetation_stress": 0.28
            }
        }
    }


def download_imd_data(force: bool = False) -> Path:
    """Download and cache IMD climate data.
    
    Args:
        force: Force re-download even if cached.
        
    Returns:
        Path to cached JSON file.
    """
    cache_file = PROCESSED_DIR / "imd_climate_data.json"
    
    if cache_file.exists() and not force:
        logger.info("Using cached IMD data: %s", cache_file)
        return cache_file
    
    try:
        # TODO: Implement real IMD FTP download
        # For now, generate synthetic data
        data = generate_synthetic_imd_data()
        
        with open(cache_file, "w") as f:
            json.dump(data, f, indent=2)
        
        logger.info("IMD data saved to: %s", cache_file)
        return cache_file
        
    except Exception as e:
        logger.error("Failed to download IMD data: %s", e)
        raise


def download_ndvi_data(force: bool = False) -> Path:
    """Download and cache vegetation index (NDVI) data.
    
    Args:
        force: Force re-download even if cached.
        
    Returns:
        Path to cached JSON file.
    """
    cache_file = PROCESSED_DIR / "ndvi_data.json"
    
    if cache_file.exists() and not force:
        logger.info("Using cached NDVI data: %s", cache_file)
        return cache_file
    
    try:
        # TODO: Implement real ISRO MOSDAC download
        data = generate_synthetic_ndvi_data()
        
        with open(cache_file, "w") as f:
            json.dump(data, f, indent=2)
        
        logger.info("NDVI data saved to: %s", cache_file)
        return cache_file
        
    except Exception as e:
        logger.error("Failed to download NDVI data: %s", e)
        raise


def get_imd_data() -> dict:
    """Load IMD data from cache or download if necessary.
    
    Returns:
        Dictionary with climate data.
    """
    cache_file = download_imd_data()
    with open(cache_file, "r") as f:
        return json.load(f)


def get_ndvi_data() -> dict:
    """Load NDVI data from cache or download if necessary.
    
    Returns:
        Dictionary with vegetation data.
    """
    cache_file = download_ndvi_data()
    with open(cache_file, "r") as f:
        return json.load(f)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    imd_data = download_imd_data(force=True)
    ndvi_data = download_ndvi_data(force=True)
    print(f"✓ IMD data: {imd_data}")
    print(f"✓ NDVI data: {ndvi_data}")
