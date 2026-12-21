"""
Pydantic schemas for Bharat Climate Sentinel MCP Server.

Defines request/response models for all API endpoints with
comprehensive validation and documentation.
"""

from datetime import date
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


# ─── Request Models ───────────────────────────────────────────────────────

class HazardImageRequest(BaseModel):
    """Request for hazard detection endpoints."""

    image_path: str = Field(
        ...,
        min_length=1,
        description="Path to the satellite image file (absolute or relative)"
    )
    district: Optional[str] = Field(
        None,
        min_length=1,
        description="Optional district name for geospatial context"
    )

    @field_validator("image_path")
    def validate_image_path(cls, v: str) -> str:
        """Validate that image_path is not empty."""
        if not v or not v.strip():
            raise ValueError("image_path cannot be empty")
        return v.strip()

    @field_validator("district")
    def validate_district(cls, v: Optional[str]) -> Optional[str]:
        """Validate and normalize district name."""
        if v is not None and not v.strip():
            return None
        return v.strip() if v else None


class HistoryRequest(BaseModel):
    """Request for historical event retrieval."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Natural language query for semantic search"
    )
    n_results: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of results to return (1-20)"
    )
    event_type: Optional[str] = Field(
        None,
        description="Optional filter by event type (heatwave, drought, flood, cyclone)"
    )

    @field_validator("query")
    def validate_query(cls, v: str) -> str:
        """Validate that query is not empty."""
        if not v or not v.strip():
            raise ValueError("query cannot be empty")
        return v.strip()

    @field_validator("event_type")
    def validate_event_type(cls, v: Optional[str]) -> Optional[str]:
        """Validate event type if provided."""
        if v is None:
            return None
        valid_types = {"heatwave", "drought", "flood", "cyclone"}
        if v.lower() not in valid_types:
            raise ValueError(f"event_type must be one of: {', '.join(valid_types)}")
        return v.lower()


class AdvisoryRequest(BaseModel):
    """Request for comprehensive advisory generation."""

    image_path: str = Field(
        ...,
        min_length=1,
        description="Path to the satellite image file"
    )
    hazard_type: str = Field(
        ...,
        description="Type of hazard: heatwave, drought, flood, or cyclone",
    )
    district: str = Field(
        ...,
        min_length=1,
        description="District name for geospatial analysis"
    )
    query: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional custom query for historical retrieval"
    )

    @field_validator("image_path")
    def validate_image_path(cls, v: str) -> str:
        """Validate image_path."""
        if not v or not v.strip():
            raise ValueError("image_path cannot be empty")
        return v.strip()

    @field_validator("hazard_type")
    def validate_hazard_type(cls, v: str) -> str:
        """Validate and normalize hazard type."""
        valid_types = {"heatwave", "drought", "flood", "cyclone"}
        if v.lower() not in valid_types:
            raise ValueError(f"hazard_type must be one of: {', '.join(valid_types)}")
        return v.lower()

    @field_validator("district")
    def validate_district(cls, v: str) -> str:
        """Validate and normalize district name."""
        if not v or not v.strip():
            raise ValueError("district cannot be empty")
        return v.strip()


# ─── Response Models ──────────────────────────────────────────────────────

class DIPResult(BaseModel):
    """Digital Image Processing (DIP) analysis result."""

    hazard_detected: bool = Field(..., description="Whether hazard was detected")
    classification: str = Field(..., description="Hazard classification label")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score (0-1)")
    risk_score: float = Field(..., ge=0, le=100, description="Risk score (0-100)")
    analysis: dict = Field(..., description="Detailed technical analysis")


class ENSOResult(BaseModel):
    """ENSO phase classification result."""

    phase: str = Field(
        ...,
        description="ENSO phase: EL_NINO, LA_NINA, or NORMAL"
    )
    oni_value: float = Field(..., description="Oceanic Niño Index value")
    year: int = Field(..., ge=1950, le=2100, description="Year of the observation")
    monsoon_impact: str = Field(
        ...,
        description="Impact description for Indian monsoon patterns"
    )
    data_status: Optional[str] = Field(None, description="Observed file or unavailable fallback")
    source: Optional[str] = Field(None, description="Source attribution for ENSO data")


class GeospatialResult(BaseModel):
    """Geospatial district risk assessment result."""

    district: str = Field(..., description="District name")
    hazard_type: str = Field(..., description="Type of hazard assessed")
    historical_frequency: float = Field(
        ...,
        ge=0,
        description="Historical event frequency (events per decade)"
    )
    risk_level: str = Field(..., description="Risk level: LOW, MEDIUM, or HIGH")
    vulnerability_score: float = Field(
        ...,
        ge=0,
        le=100,
        description="Vulnerability score (0-100)"
    )


class HistoricalEvent(BaseModel):
    """Historical climate event from RAG retrieval."""

    text: str = Field(..., description="Event description text")
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Event metadata (source, date, type, etc.)"
    )
    similarity_score: Optional[float] = Field(
        None,
        ge=0,
        le=1,
        description="Semantic similarity score to query"
    )


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Overall system status (healthy, degraded, unhealthy)")
    version: str = Field(..., description="API version")
    services: dict[str, str] = Field(
        ...,
        description="Service status mapping (service_name: status_description)"
    )


class AdvisoryResult(BaseModel):
    """Comprehensive multi-source advisory result."""

    district: str = Field(..., description="Target district")
    hazard_type: str = Field(..., description="Type of hazard (uppercase)")
    alert_level: str = Field(
        ...,
        description="Alert level: GREEN (low), YELLOW (moderate), ORANGE (high), RED (extreme)"
    )
    dip_result: DIPResult = Field(..., description="Digital image processing analysis")
    enso_result: ENSOResult = Field(..., description="ENSO phase classification")
    geospatial_result: GeospatialResult = Field(..., description="Geospatial risk assessment")
    historical_events: list[HistoricalEvent] = Field(
        ...,
        description="Related historical events from semantic search"
    )
    advisory_text: str = Field(..., description="Comprehensive advisory text with recommendations")
    recommended_actions: list[str] = Field(
        ...,
        description="Actionable recommendations for authorities"
    )
    risk_score_composite: float = Field(
        ...,
        ge=0,
        le=100,
        description="Composite risk score (0-100) fusing all sources"
    )
    recommended_actions: list[str] = Field(..., description="Recommended mitigation actions")
    risk_score_composite: float = Field(
        ..., ge=0, le=100, description="Composite risk score across all sources"
    )


class TemperaturePredictionRequest(BaseModel):
    """Request for an experimental next-day temperature prediction."""

    target_date: date = Field(..., description="Forecast target date")
    latitude: float = Field(..., ge=6.0, le=38.0, description="Grid latitude")
    longitude: float = Field(..., ge=66.0, le=99.0, description="Grid longitude")
    tmax_c: float = Field(..., description="Current observed Tmax in degrees Celsius")
    tmin_c: float = Field(..., description="Current observed Tmin in degrees Celsius")
    tmax_lag1: float = Field(..., description="Previous-day Tmax in degrees Celsius")
    tmin_lag1: float = Field(..., description="Previous-day Tmin in degrees Celsius")

    @field_validator("tmin_c")
    @classmethod
    def validate_minimum_temperature(cls, value: float, info: Any) -> float:
        tmax = info.data.get("tmax_c")
        if tmax is not None and value > tmax:
            raise ValueError("tmin_c must be less than or equal to tmax_c")
        return value

    @field_validator("tmin_lag1")
    @classmethod
    def validate_lag_temperature(cls, value: float, info: Any) -> float:
        tmax_lag1 = info.data.get("tmax_lag1")
        if tmax_lag1 is not None and value > tmax_lag1:
            raise ValueError("tmin_lag1 must be less than or equal to tmax_lag1")
        return value


class TemperaturePredictionResponse(BaseModel):
    """Experimental next-day temperature prediction response."""

    target_date: date
    latitude: float
    longitude: float
    tmax_c: float = Field(..., description="Experimental predicted next-day Tmax")
    tmin_c: float = Field(..., description="Experimental predicted next-day Tmin")
    prediction_type: str = "experimental_ml_prediction"
    forecast_horizon: str = "Next day"
    limitations: list[str] = [
        "Experimental model output, not an operational forecast.",
        "Valid for the IMD 1-degree gridded-temperature context.",
        "Accuracy estimates must not be presented as guaranteed future performance.",
    ]
