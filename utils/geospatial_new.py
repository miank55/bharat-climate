"""
Geospatial utilities for Indian states and cities.

Provides:
- State/city lookup
- Coordinate retrieval
- Hazard risk by location
- City filtering by state
"""

import logging
import json
from pathlib import Path
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

LOCATIONS_FILE = Path("data/india_locations.json")


def load_india_locations() -> dict:
    """Load India locations from JSON file.
    
    Returns:
        Dictionary with states and cities.
        
    Raises:
        FileNotFoundError: If locations file not found.
    """
    if not LOCATIONS_FILE.exists():
        logger.error(f"Locations file not found: {LOCATIONS_FILE}")
        raise FileNotFoundError(f"Please ensure {LOCATIONS_FILE} exists")
    
    with open(LOCATIONS_FILE, "r") as f:
        data = json.load(f)
    
    logger.debug(f"Loaded {len(data['states'])} states from {LOCATIONS_FILE}")
    return data


def get_all_states() -> List[str]:
    """Get list of all Indian states and union territories.
    
    Returns:
        Sorted list of state names.
    """
    try:
        data = load_india_locations()
        return sorted(data["states"].keys())
    except Exception as e:
        logger.error(f"Failed to load states: {e}")
        return []


def get_cities_for_state(state: str) -> List[str]:
    """Get list of cities for a given state.
    
    Args:
        state: State name (case-insensitive).
        
    Returns:
        List of city names or empty list if state not found.
    """
    try:
        data = load_india_locations()
        
        # Case-insensitive lookup
        for s, s_data in data["states"].items():
            if s.lower() == state.lower():
                return s_data.get("cities", [])
        
        logger.warning(f"State '{state}' not found in database")
        return []
        
    except Exception as e:
        logger.error(f"Failed to get cities for state '{state}': {e}")
        return []


def get_state_coordinates(state: str) -> Optional[tuple]:
    """Get latitude/longitude for a state (capital city center).
    
    Args:
        state: State name.
        
    Returns:
        Tuple of (latitude, longitude) or None if not found.
    """
    try:
        data = load_india_locations()
        
        for s, s_data in data["states"].items():
            if s.lower() == state.lower():
                lat = s_data.get("lat")
                lon = s_data.get("lon")
                if lat and lon:
                    return (lat, lon)
        
        logger.warning(f"Coordinates not found for state: {state}")
        return None
        
    except Exception as e:
        logger.error(f"Failed to get coordinates for state '{state}': {e}")
        return None


def search_by_city(city: str) -> Optional[Dict[str, Any]]:
    """Search for a city and return its state and coordinates.
    
    Args:
        city: City name.
        
    Returns:
        Dictionary with state, city, coordinates, or None if not found.
    """
    try:
        data = load_india_locations()
        
        for state_name, state_data in data["states"].items():
            cities = state_data.get("cities", [])
            for city_name in cities:
                if city_name.lower() == city.lower():
                    return {
                        "state": state_name,
                        "city": city_name,
                        "lat": state_data.get("lat"),
                        "lon": state_data.get("lon")
                    }
        
        logger.info(f"City '{city}' not found in database")
        return None
        
    except Exception as e:
        logger.error(f"Failed to search for city '{city}': {e}")
        return None


def get_state_risk_profile(state: str, hazard_type: str = "all") -> Dict[str, Any]:
    """Get hazard risk profile for a state.
    
    Args:
        state: State name.
        hazard_type: Hazard type filter ('heatwave', 'drought', 'flood', 'cyclone', 'all').
        
    Returns:
        Dictionary with risk data or None if state not found.
    """
    # Import here to avoid circular imports
    from data.historical_disasters import search_disasters_by_state
    
    try:
        coords = get_state_coordinates(state)
        if not coords:
            return None
        
        disasters = search_disasters_by_state(state)
        
        # Filter by hazard if specified
        if hazard_type.lower() != "all":
            disasters = [d for d in disasters if d["event_type"].lower() == hazard_type.lower()]
        
        # Compute risk profile
        event_count = len(disasters)
        avg_casualties = sum(d.get("casualties", 0) for d in disasters) / event_count if event_count > 0 else 0
        
        risk_level = "HIGH" if event_count >= 3 else "MODERATE" if event_count >= 1 else "LOW"
        
        return {
            "state": state,
            "coordinates": coords,
            "total_events": len(disasters),
            "filtered_events": event_count,
            "avg_casualties": round(avg_casualties, 0),
            "risk_level": risk_level,
            "hazard_types": list(set(d["event_type"] for d in disasters)),
            "recent_event": disasters[0] if disasters else None
        }
        
    except Exception as e:
        logger.error(f"Failed to get risk profile for state '{state}': {e}")
        return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Test functions
    states = get_all_states()
    print(f"✓ Total states/UTs: {len(states)}")
    print(f"  First 5: {states[:5]}")
    
    # Test state lookup
    cities = get_cities_for_state("Maharashtra")
    print(f"\n✓ Cities in Maharashtra: {cities}")
    
    # Test coordinates
    coords = get_state_coordinates("Tamil Nadu")
    print(f"\n✓ Tamil Nadu coordinates: {coords}")
    
    # Test city search
    city_info = search_by_city("Mumbai")
    print(f"\n✓ City search (Mumbai): {city_info}")
    
    # Test risk profile
    risk = get_state_risk_profile("Maharashtra", "Flood")
    print(f"\n✓ Maharashtra flood risk: {risk}")
