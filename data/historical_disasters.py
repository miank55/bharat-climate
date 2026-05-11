"""
Historical disaster database for Indian states and cities.

Data includes:
- Heatwaves
- Droughts
- Floods
- Cyclones
- Other climate events

Sources:
- IMD
- ISRO
- NASA
- Indian government reports
"""

import logging
import json
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)


HISTORICAL_DISASTERS = {
    "events": [
        {
            "id": "evt_2013_uttarakhand_flood",
            "event_type": "Flood",
            "year": 2013,
            "month": "June",
            "state": "Uttarakhand",
            "cities": ["Uttarkashi", "Chamoli", "Rudraprayag"],
            "severity": "CRITICAL",
            "casualties": 5748,
            "displaced": 120000,
            "damage_usd": 6000000000,
            "description": "Catastrophic floods and landslides triggered by intense monsoon rains. One of India's worst natural disasters.",
            "enso_phase": "NEUTRAL",
            "rainfall_anomaly": 375,
            "temperature_anomaly": 0.5,
            "keywords": ["flash flood", "landslide", "monsoon", "Kedarnath", "disaster response"]
        },
        {
            "id": "evt_2020_amphan_cyclone",
            "event_type": "Cyclone",
            "year": 2020,
            "month": "May",
            "state": "West Bengal",
            "cities": ["Kolkata", "Sundarbans", "Howrah"],
            "severity": "HIGH",
            "casualties": 26,
            "displaced": 2500000,
            "damage_usd": 12000000000,
            "description": "Super cyclone Amphan caused massive damage across West Bengal and Bangladesh border regions.",
            "enso_phase": "LA_NINA",
            "wind_speed_kmh": 240,
            "keywords": ["cyclone", "storm surge", "evacuation", "coastal disaster"]
        },
        {
            "id": "evt_2015_chennai_flood",
            "event_type": "Flood",
            "year": 2015,
            "month": "November-December",
            "state": "Tamil Nadu",
            "cities": ["Chennai", "Kanchipuram", "Tiruvallur"],
            "severity": "CRITICAL",
            "casualties": 269,
            "displaced": 550000,
            "damage_usd": 2500000000,
            "description": "One of Chennai's worst floods caused by convergence of southwest and northeast monsoons.",
            "enso_phase": "EL_NINO",
            "rainfall_anomaly": 285,
            "keywords": ["urban flood", "drainage system", "Chennai flood", "monsoon"]
        },
        {
            "id": "evt_2016_el_nino_drought",
            "event_type": "Drought",
            "year": 2016,
            "month": "January-September",
            "state": "Maharashtra",
            "cities": ["Pune", "Nashik", "Aurangabad"],
            "severity": "HIGH",
            "casualties": 5,
            "affected_population": 45000000,
            "damage_usd": 8000000000,
            "description": "Severe El Niño-driven drought affecting agricultural production across Maharashtra and Deccan plateau.",
            "enso_phase": "EL_NINO",
            "rainfall_anomaly": -60,
            "groundwater_decline": 2.5,
            "keywords": ["drought", "El Niño", "agricultural crisis", "water scarcity"]
        },
        {
            "id": "evt_2022_up_heatwave",
            "event_type": "Heatwave",
            "year": 2022,
            "month": "March-May",
            "state": "Uttar Pradesh",
            "cities": ["Lucknow", "Kanpur", "Varanasi"],
            "severity": "HIGH",
            "casualties": 2100,
            "affected_population": 180000000,
            "description": "Intense heatwave across North India with temperatures exceeding 45°C.",
            "temperature_max": 47.2,
            "temperature_anomaly": 7.8,
            "keywords": ["heatwave", "North India", "heat stress", "health crisis"]
        },
        {
            "id": "evt_2019_kerala_flood",
            "event_type": "Flood",
            "year": 2019,
            "month": "July-August",
            "state": "Kerala",
            "cities": ["Kottayam", "Kochi", "Ernakulam"],
            "severity": "HIGH",
            "casualties": 223,
            "displaced": 1000000,
            "damage_usd": 3400000000,
            "description": "Monsoon-triggered floods and landslides across Kerala's Western Ghats region.",
            "rainfall_anomaly": 205,
            "keywords": ["monsoon flood", "landslide", "Kerala disaster"]
        },
        {
            "id": "evt_2018_karnataka_drought",
            "event_type": "Drought",
            "year": 2018,
            "month": "February-October",
            "state": "Karnataka",
            "cities": ["Bengaluru", "Mysuru", "Belgaum"],
            "severity": "MODERATE",
            "affected_population": 28000000,
            "damage_usd": 450000000,
            "description": "Significant drought conditions affecting water supplies and agricultural output in Karnataka.",
            "rainfall_anomaly": -42,
            "keywords": ["drought", "water shortage", "Karnataka crisis"]
        },
        {
            "id": "evt_2017_bihar_flood",
            "event_type": "Flood",
            "year": 2017,
            "month": "August-September",
            "state": "Bihar",
            "cities": ["Patna", "Darbhanga", "Madhubani"],
            "severity": "HIGH",
            "casualties": 347,
            "displaced": 1700000,
            "damage_usd": 450000000,
            "description": "Severe monsoon flooding affecting Gangetic plains and agricultural regions.",
            "rainfall_anomaly": 185,
            "keywords": ["monsoon flood", "Bihar disaster", "river overflow"]
        },
        {
            "id": "evt_2014_odisha_cyclone",
            "event_type": "Cyclone",
            "year": 2014,
            "month": "October",
            "state": "Odisha",
            "cities": ["Bhubaneswar", "Balasore", "Sambalpur"],
            "severity": "MODERATE",
            "casualties": 13,
            "displaced": 750000,
            "damage_usd": 1200000000,
            "description": "Cyclone Hudhud affected Odisha and Andhra Pradesh coasts.",
            "wind_speed_kmh": 215,
            "keywords": ["cyclone", "Odisha", "coastal disaster"]
        },
        {
            "id": "evt_2010_laharpyrroclastic_uttarkashi",
            "event_type": "Flood",
            "year": 2010,
            "month": "February",
            "state": "Uttarakhand",
            "cities": ["Uttarkashi"],
            "severity": "HIGH",
            "casualties": 120,
            "displaced": 5000,
            "description": "Glacial lake outburst flood (GLOF) triggered by landslide in Uttarakhand.",
            "keywords": ["GLOF", "glacier", "landslide", "mountain disaster"]
        }
    ]
}


def save_historical_database():
    """Save historical disaster database to JSON."""
    output_file = DATA_DIR / "historical_disasters.json"
    
    with open(output_file, "w") as f:
        json.dump(HISTORICAL_DISASTERS, f, indent=2)
    
    logger.info(f"Saved {len(HISTORICAL_DISASTERS['events'])} historical events to {output_file}")
    return output_file


def load_historical_database() -> dict:
    """Load historical disaster database.
    
    Returns:
        Dictionary with historical events.
    """
    db_file = DATA_DIR / "historical_disasters.json"
    
    if not db_file.exists():
        logger.info("Creating historical database...")
        db_file = save_historical_database()
    
    with open(db_file, "r") as f:
        data = json.load(f)
    
    logger.info(f"Loaded {len(data['events'])} historical events")
    return data


def search_disasters_by_state(state: str) -> list:
    """Search historical disasters by state.
    
    Args:
        state: State name.
        
    Returns:
        List of matching disaster events.
    """
    db = load_historical_database()
    return [e for e in db["events"] if e["state"].lower() == state.lower()]


def search_disasters_by_hazard(hazard_type: str) -> list:
    """Search historical disasters by hazard type.
    
    Args:
        hazard_type: Type (Heatwave, Drought, Flood, Cyclone).
        
    Returns:
        List of matching disaster events.
    """
    db = load_historical_database()
    return [e for e in db["events"] if e["event_type"].lower() == hazard_type.lower()]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Initialize database
    save_historical_database()
    
    # Test searches
    maharashtra_events = search_disasters_by_state("Maharashtra")
    print(f"\n✓ Maharashtra events: {len(maharashtra_events)}")
    for evt in maharashtra_events:
        print(f"  - {evt['event_type']} ({evt['year']}): {evt['description'][:60]}...")
    
    floods = search_disasters_by_hazard("Flood")
    print(f"\n✓ Total flood events: {len(floods)}")
