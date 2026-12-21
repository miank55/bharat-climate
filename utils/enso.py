"""
ENSO (El Niño Southern Oscillation) classification module.

Retrieves and classifies current ENSO phase from NOAA ONI data.
"""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# Default ENSO data file
ENSO_DATA_FILE = os.getenv("ENSO_DATA_FILE", "data/enso_oni.csv")


def get_current_enso() -> dict[str, any]:
    """Retrieve the current ENSO phase classification.

    Reads ENSO ONI data and returns the most recent phase:
    - EL_NINO: ONI > +0.5
    - LA_NINA: ONI < -0.5
    - NORMAL: -0.5 <= ONI <= +0.5

    Returns:
        Dictionary with keys: phase, oni_value, year, monsoon_impact.
    """
    try:
        # Try to load from CSV file
        enso_data = _load_enso_data()
        if enso_data:
            return enso_data
    except Exception as e:
        logger.warning("Failed to load ENSO data from file: %s", e)

    # Fallback to default neutral state
    logger.info("Using default ENSO state (NORMAL)")
    return {
        "phase": "NORMAL",
        "oni_value": 0.0,
        "year": 2024,
        "data_status": "unavailable",
        "source": "No authoritative ONI source file is currently configured.",
        "description": "ENSO data is unavailable; neutral status is a fallback placeholder, not an observation.",
        "monsoon_impact": "Monsoon impact cannot be inferred without a current authoritative ONI observation.",
    }


def classify_enso(oni_value: float) -> str:
    """Classify ENSO phase based on ONI value.

    Args:
        oni_value: Oceanic Niño Index value.

    Returns:
        ENSO phase string: EL_NINO, LA_NINA, or NORMAL.
    """
    if oni_value > 0.5:
        return "EL_NINO"
    elif oni_value < -0.5:
        return "LA_NINA"
    else:
        return "NORMAL"


def _load_enso_data() -> dict[str, any] | None:
    """Load ENSO data from CSV file.

    Expected CSV format:
    Year, Month, ONI
    2024, 1, 0.45
    ...

    Returns:
        Dictionary with latest ENSO data, or None if file not found/invalid.
    """
    data_path = Path(ENSO_DATA_FILE)
    if not data_path.exists():
        logger.debug("ENSO data file not found: %s", ENSO_DATA_FILE)
        return None

    try:
        with open(data_path, "r") as f:
            lines = f.readlines()

        if len(lines) < 2:
            logger.warning("ENSO data file is empty or malformed")
            return None

        # Skip header, get last data line
        last_line = lines[-1].strip()
        parts = last_line.split(",")

        if len(parts) < 3:
            logger.warning("ENSO data line format invalid: %s", last_line)
            return None

        year = int(parts[0].strip())
        month = int(parts[1].strip())
        oni_value = float(parts[2].strip())

        phase = classify_enso(oni_value)
        monsoon_impact = _get_monsoon_impact(phase, oni_value)
        description = _get_enso_description(phase, oni_value)

        logger.info("Loaded ENSO data: Year=%d, Month=%d, ONI=%.2f, Phase=%s", year, month, oni_value, phase)

        return {
            "phase": phase,
            "oni_value": round(oni_value, 2),
            "year": year,
            "data_status": "observed_file",
            "source": "Local ONI CSV configured by ENSO_DATA_FILE",
            "description": description,
            "monsoon_impact": monsoon_impact,
        }

    except Exception as e:
        logger.error("Failed to parse ENSO data: %s", e)
        return None


def _get_monsoon_impact(phase: str, oni_value: float) -> str:
    """Get expected monsoon impact based on ENSO phase.

    Args:
        phase: ENSO phase (EL_NINO, LA_NINA, NORMAL).
        oni_value: ONI value for severity context.

    Returns:
        Impact description string.
    """
    if phase == "EL_NINO":
        if oni_value > 1.5:
            return (
                "Strong El Niño: Expect suppressed Indian summer monsoon, "
                "potential for below-normal rainfall and drought risk."
            )
        else:
            return (
                "Weak El Niño: Indian summer monsoon likely to be modestly suppressed. "
                "Monitor for rainfall deficit."
            )
    elif phase == "LA_NINA":
        if oni_value < -1.5:
            return (
                "Strong La Niña: Enhanced Indian summer monsoon activity expected. "
                "Monitor for excess rainfall and flood risk."
            )
        else:
            return (
                "Weak La Niña: Indian summer monsoon likely to be modestly enhanced. "
                "Above-normal rainfall possible."
            )
    else:  # NORMAL
        return "ENSO in neutral phase. Standard monsoon patterns expected."


def _get_enso_description(phase: str, oni_value: float) -> str:
    """Get ENSO phase description for UI display.

    Args:
        phase: ENSO phase (EL_NINO, LA_NINA, NORMAL).
        oni_value: ONI value for severity context.

    Returns:
        Description string.
    """
    if phase == "EL_NINO":
        if oni_value > 1.5:
            return "Strong El Niño phase with significantly warmed equatorial Pacific waters."
        else:
            return "Weak El Niño phase with modest ocean warming conditions."
    elif phase == "LA_NINA":
        if oni_value < -1.5:
            return "Strong La Niña phase with cooled equatorial Pacific waters."
        else:
            return "Weak La Niña phase with modest ocean cooling conditions."
    else:  # NORMAL
        return "Neutral ENSO phase with balanced ocean-atmosphere conditions."
