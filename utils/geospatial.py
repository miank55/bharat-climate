"""
Geospatial risk assessment for Indian districts.

Provides district-level hazard risk scoring based on historical data and vulnerability.
Handles district-specific climate risk profiles for heatwave, drought, flood, and cyclone hazards.
"""

import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

# Sample district vulnerability data for India
# Structure: district -> hazard_type -> {historical_frequency, risk_level, vulnerability_score}
DISTRICT_HAZARD_DATA = {
    "default": {
        "heatwave": {"historical_frequency": 2.5, "risk_level": "MEDIUM", "vulnerability_score": 45},
        "drought": {"historical_frequency": 3.0, "risk_level": "MEDIUM", "vulnerability_score": 55},
        "flood": {"historical_frequency": 2.0, "risk_level": "MEDIUM", "vulnerability_score": 40},
        "cyclone": {"historical_frequency": 1.5, "risk_level": "LOW", "vulnerability_score": 30},
    },
    "maharashtra": {
        "heatwave": {"historical_frequency": 4.0, "risk_level": "HIGH", "vulnerability_score": 70},
        "drought": {"historical_frequency": 3.5, "risk_level": "HIGH", "vulnerability_score": 65},
        "flood": {"historical_frequency": 2.5, "risk_level": "MEDIUM", "vulnerability_score": 50},
        "cyclone": {"historical_frequency": 1.0, "risk_level": "LOW", "vulnerability_score": 25},
    },
    "bihar": {
        "heatwave": {"historical_frequency": 3.0, "risk_level": "MEDIUM", "vulnerability_score": 50},
        "drought": {"historical_frequency": 2.0, "risk_level": "MEDIUM", "vulnerability_score": 45},
        "flood": {"historical_frequency": 5.0, "risk_level": "HIGH", "vulnerability_score": 80},
        "cyclone": {"historical_frequency": 0.5, "risk_level": "LOW", "vulnerability_score": 20},
    },
    "tamil_nadu": {
        "heatwave": {"historical_frequency": 5.0, "risk_level": "HIGH", "vulnerability_score": 75},
        "drought": {"historical_frequency": 4.0, "risk_level": "HIGH", "vulnerability_score": 70},
        "flood": {"historical_frequency": 2.0, "risk_level": "MEDIUM", "vulnerability_score": 40},
        "cyclone": {"historical_frequency": 3.0, "risk_level": "MEDIUM", "vulnerability_score": 55},
    },
    "west_bengal": {
        "heatwave": {"historical_frequency": 2.5, "risk_level": "MEDIUM", "vulnerability_score": 45},
        "drought": {"historical_frequency": 1.5, "risk_level": "LOW", "vulnerability_score": 35},
        "flood": {"historical_frequency": 4.5, "risk_level": "HIGH", "vulnerability_score": 75},
        "cyclone": {"historical_frequency": 2.5, "risk_level": "MEDIUM", "vulnerability_score": 50},
    },
}

VALID_HAZARD_TYPES = {"heatwave", "drought", "flood", "cyclone"}
VALID_RISK_LEVELS = {"LOW", "MEDIUM", "HIGH"}


def get_district_risk(district: str, hazard_type: str) -> dict[str, Any]:
    """Get geospatial risk assessment for a district and hazard type.

    Args:
        district: District name (e.g., "Maharashtra", "Bihar"). Case-insensitive.
        hazard_type: Type of hazard (heatwave, drought, flood, cyclone). Case-insensitive.

    Returns:
        Dictionary with keys: district, hazard_type, historical_frequency,
        risk_level, vulnerability_score.

    Raises:
        ValueError: If hazard_type is not valid.
        TypeError: If inputs are not strings.
    """
    # Input validation
    if not isinstance(district, str):
        raise TypeError(f"district must be str, got {type(district).__name__}")
    if not isinstance(hazard_type, str):
        raise TypeError(f"hazard_type must be str, got {type(hazard_type).__name__}")

    if not district or not district.strip():
        logger.warning("Empty district name provided, using default profile")
        district = "default"

    if not hazard_type or not hazard_type.strip():
        raise ValueError("hazard_type cannot be empty")

    # Normalize inputs
    district_key = district.strip().lower().replace(" ", "_")
    hazard_key = hazard_type.strip().lower()

    # Validate hazard type
    if hazard_key not in VALID_HAZARD_TYPES:
        raise ValueError(
            f"Invalid hazard_type '{hazard_type}'. Must be one of: {', '.join(VALID_HAZARD_TYPES)}"
        )

    # Lookup district data
    if district_key not in DISTRICT_HAZARD_DATA:
        logger.warning(
            "District '%s' not in database (key: %s). Using default risk profile.",
            district, district_key
        )
        district_data = DISTRICT_HAZARD_DATA["default"]
    else:
        district_data = DISTRICT_HAZARD_DATA[district_key]

    # Lookup hazard data
    if hazard_key not in district_data:
        logger.warning(
            "Hazard '%s' not found for district '%s'. Using default profile.",
            hazard_type, district,
        )
        hazard_data = DISTRICT_HAZARD_DATA["default"][hazard_key]
    else:
        hazard_data = district_data[hazard_key]

    # Validate and extract data
    historical_freq = hazard_data.get("historical_frequency", 0.0)
    risk_level = hazard_data.get("risk_level", "MEDIUM")
    vuln_score = hazard_data.get("vulnerability_score", 50)

    # Ensure risk_level is valid
    if risk_level not in VALID_RISK_LEVELS:
        logger.warning("Invalid risk_level '%s', using MEDIUM", risk_level)
        risk_level = "MEDIUM"

    # Ensure vulnerability score is in valid range
    if not isinstance(vuln_score, (int, float)) or vuln_score < 0 or vuln_score > 100:
        logger.warning("Invalid vulnerability_score %s, using 50", vuln_score)
        vuln_score = 50

    result = {
        "district": district.strip(),
        "hazard_type": hazard_key,
        "historical_frequency": float(historical_freq),
        "risk_level": risk_level,
        "vulnerability_score": float(vuln_score),
    }

    logger.debug(
        "GEOSPATIAL_RISK — district: %s, hazard: %s, risk_level: %s, score: %.1f",
        result["district"], result["hazard_type"], result["risk_level"], result["vulnerability_score"]
    )

    return result


def get_all_districts() -> list[str]:
    """Get list of all known districts in the database.

    Returns:
        List of district names (with 'default' as first entry).
    """
    return ["default"] + [d.replace("_", " ").title() for d in DISTRICT_HAZARD_DATA.keys() if d != "default"]


def extract_hotspots(district: str, hazard_type: str) -> dict[str, Any]:
    """Extract high-risk hotspots within a district for a given hazard.

    This is a placeholder for future GIS-based hotspot extraction.

    Args:
        district: District name.
        hazard_type: Type of hazard.

    Returns:
        Dictionary with hotspot information.
    """
    risk_data = get_district_risk(district, hazard_type)
    return {
        "district": district,
        "hazard_type": hazard_type,
        "hotspot_count": max(1, int(risk_data["vulnerability_score"] / 25)),
        "coverage_percent": min(100, risk_data["vulnerability_score"] * 0.8),
        "note": "GIS-based hotspot extraction coming in v2.0",
    }
