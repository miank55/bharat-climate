"""
Decision engine for generating climate risk advisories.

Combines signals from DIP, ENSO, geospatial, and historical data to produce alerts.
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


def generate_advisory(
    dip_result: dict[str, Any],
    enso_result: dict[str, Any],
    geo_result: dict[str, Any],
    hazard_type: str,
    district: str,
    historical_events: list[dict[str, Any]],
) -> dict[str, Any]:
    """Generate comprehensive advisory by fusing multiple data sources.

    Args:
        dip_result: Digital image processing analysis result.
        enso_result: ENSO phase classification result.
        geo_result: Geospatial district risk assessment result.
        hazard_type: Type of hazard (heatwave, drought, flood, cyclone).
        district: Target district name.
        historical_events: List of relevant historical climate events.

    Returns:
        Advisory result with alert_level, advisory_text, and recommended_actions.
    """
    # Compute composite risk score from multiple sources
    dip_risk = dip_result.get("risk_score", 0) / 100.0
    geo_risk = geo_result.get("vulnerability_score", 0) / 100.0
    historical_severity = min(1.0, len(historical_events) * 0.1)  # Proxy for historical frequency

    # Weight contributions
    composite_score = (dip_risk * 0.5 + geo_risk * 0.3 + historical_severity * 0.2) * 100

    # Determine alert level based on composite score
    if composite_score >= 75:
        alert_level = "RED"
        severity_text = "EXTREME RISK"
    elif composite_score >= 50:
        alert_level = "ORANGE"
        severity_text = "HIGH RISK"
    elif composite_score >= 25:
        alert_level = "YELLOW"
        severity_text = "MODERATE RISK"
    else:
        alert_level = "GREEN"
        severity_text = "LOW RISK"

    # Build advisory text
    dip_confidence = dip_result.get("confidence", 0.0)
    geo_freq = geo_result.get("historical_frequency", 0.0)
    enso_phase = enso_result.get("phase", "NORMAL")

    advisory_text = (
        f"**{severity_text} ALERT for {hazard_type.upper()} in {district}**\n\n"
        f"DIP Analysis: {dip_result.get('classification', 'Unknown')} "
        f"(confidence: {dip_confidence:.0%})\n"
        f"ENSO Phase: {enso_phase}\n"
        f"Geospatial Risk: {geo_result.get('risk_level', 'MODERATE')}\n"
        f"Historical Frequency: {geo_freq:.1f} events per decade\n\n"
        f"Composite Risk Score: {composite_score:.1f}/100"
    )

    # Generate recommended actions based on hazard type and alert level
    actions = _generate_actions(hazard_type, alert_level, enso_phase)

    # Component scores for detailed breakdown
    component_scores = {
        "dip_risk": round(dip_risk * 100, 1),
        "geo_risk": round(geo_risk * 100, 1),
        "enso_modifier": round(historical_severity * 100, 1),
        "history_risk": round(historical_severity * 100, 1),
    }

    return {
        "alert_level": alert_level,
        "advisory_text": advisory_text,
        "recommended_actions": actions,
        "risk_score_composite": round(composite_score, 1),
        "component_scores": component_scores,
    }


def _generate_actions(hazard_type: str, alert_level: str, enso_phase: str) -> list[str]:
    """Generate recommended actions based on hazard and alert level.

    Args:
        hazard_type: Type of hazard.
        alert_level: Alert level (GREEN, YELLOW, ORANGE, RED).
        enso_phase: Current ENSO phase.

    Returns:
        List of recommended action strings.
    """
    actions = []

    # Base actions by hazard type
    if hazard_type.lower() == "heatwave":
        actions.extend([
            "Issue public health advisories for vulnerable populations",
            "Prepare cooling centres in urban areas",
            "Monitor power grid demand and supply",
        ])
    elif hazard_type.lower() == "drought":
        actions.extend([
            "Activate water conservation protocols",
            "Monitor groundwater levels",
            "Prepare agricultural support schemes",
        ])
    elif hazard_type.lower() == "flood":
        actions.extend([
            "Activate flood early warning systems",
            "Prepare evacuation routes and shelters",
            "Stock emergency relief supplies",
        ])
    elif hazard_type.lower() == "cyclone":
        actions.extend([
            "Issue cyclone warnings to coastal districts",
            "Evacuate vulnerable populations from low-lying areas",
            "Secure critical infrastructure and utilities",
        ])

    # Escalate based on alert level
    if alert_level in ("ORANGE", "RED"):
        actions.insert(0, f"ESCALATE: Activate {alert_level} level response protocol")
        if alert_level == "RED":
            actions.insert(1, "URGENT: Coordinate with national disaster management authority")

    # ENSO-informed actions
    if enso_phase == "EL_NINO":
        actions.append("Note: El Niño conditions may amplify effects; increase monitoring.")
    elif enso_phase == "LA_NINA":
        actions.append("Note: La Niña conditions present; adjust response strategies accordingly.")

    return actions
