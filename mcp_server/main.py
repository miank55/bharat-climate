"""
Bharat Climate Sentinel — Climate Intelligence REST API

FastAPI application exposing climate hazard detection and temperature prediction
as REST endpoints. This implementation is not an MCP protocol server.

Features:
  - Digital Image Processing (DIP) for hazard detection
  - Retrieval-Augmented Generation (RAG) for historical context
  - ENSO phase classification
  - Geospatial risk assessment
  - Multi-source advisory generation
  - Experimental Kaggle-trained Tmax/Tmin prediction
"""

import logging
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncGenerator

from dotenv import load_dotenv
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

load_dotenv()

from mcp_server.schemas import (
    AdvisoryRequest,
    AdvisoryResult,
    DIPResult,
    ENSOResult,
    GeospatialResult,
    HealthResponse,
    HistoricalEvent,
    HistoryRequest,
    HazardImageRequest,
    TemperaturePredictionRequest,
    TemperaturePredictionResponse,
)
from dip.image_processor import (
    detect_cyclone,
    detect_drought,
    detect_flood,
    detect_heatwave,
)
from rag.vector_store import VectorStore
from utils.enso import get_current_enso
from utils.geospatial import get_district_risk
from utils.decision_engine import generate_advisory
from utils.logger import setup_logging
from predictions.temperature import TemperatureModelError, TemperaturePredictionService
from utils.source_status import get_source_status

setup_logging()
logger = logging.getLogger(__name__)

# Configuration
REPORTS_DIR = os.getenv("REPORTS_DIR", "data/reports")
ALLOWED_IMAGE_DIRS = [Path(REPORTS_DIR).resolve(), Path("data").resolve()]
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000").split(",")
HAZARD_TYPES = {"heatwave", "drought", "flood", "cyclone"}

_vector_store: VectorStore | None = None
_temperature_service = TemperaturePredictionService()


def _validate_image_path(image_path: str) -> Path:
    """Validate that image path is safe and within allowed directories.

    Args:
        image_path: Path string to validate.

    Returns:
        Validated Path object.

    Raises:
        HTTPException: If path is invalid or outside allowed directories.
    """
    try:
        path = Path(image_path).resolve()
    except Exception as e:
        logger.warning("Invalid image path: %s — %s", image_path, e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file path: {image_path}"
        )

    # Check if path is within allowed directories
    if not any(path.is_relative_to(allowed) for allowed in ALLOWED_IMAGE_DIRS):
        logger.warning("Path traversal attempt detected: %s", image_path)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to this path is not allowed."
        )

    if not path.exists():
        logger.warning("Image file not found: %s", path)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Image file not found: {image_path}"
        )

    if not path.is_file():
        logger.warning("Path is not a file: %s", path)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Path must point to a file, not a directory."
        )

    return path


def get_vector_store() -> VectorStore:
    """Return the singleton VectorStore, initialising if needed.

    Returns:
        Initialised VectorStore instance.

    Raises:
        RuntimeError: If vector store initialization fails.
    """
    global _vector_store
    if _vector_store is None:
        try:
            _vector_store = VectorStore()
            if _vector_store.collection_count() == 0:
                logger.info("Ingesting documents into vector store on startup.")
                _vector_store.ingest_documents(REPORTS_DIR)
            logger.info("Vector store initialized with %d documents", _vector_store.collection_count())
        except Exception as e:
            logger.error("Failed to initialize vector store: %s", e, exc_info=True)
            raise RuntimeError(f"Vector store initialization failed: {e}")
    return _vector_store


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan: initialize resources on startup, clean up on shutdown."""
    logger.info("═" * 70)
    logger.info("Bharat Climate Sentinel MCP Server — STARTING")
    logger.info("═" * 70)
    
    startup_errors = []
    
    try:
        store = get_vector_store()
        logger.info("✓ Vector store ready (%d documents)", store.collection_count())
    except Exception as e:
        startup_errors.append(f"Vector store: {e}")
        logger.error("✗ Vector store initialization failed: %s", e)
    
    if startup_errors:
        logger.warning("Server started with %d error(s). Some features may be unavailable.", len(startup_errors))
    else:
        logger.info("✓ All services initialized successfully")
    
    yield
    
    logger.info("═" * 70)
    logger.info("Bharat Climate Sentinel MCP Server — SHUTTING DOWN")
    logger.info("═" * 70)


app = FastAPI(
    title="Bharat Climate Sentinel — Climate Intelligence REST API",
    description=(
        "Climate intelligence REST API for India using RAG + DIP + geospatial analysis.\n\n"
        "This implementation is a FastAPI REST service; it is not an MCP protocol server.\n\n"
        "Exposes tools for detecting heatwave, drought, flood, and cyclone hazards "
        "using satellite image analysis, historical RAG retrieval, ENSO classification, "
        "and geospatial district risk scoring."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS: Restrict to allowed origins (security hardening)
cors_origins = [origin.strip() for origin in ALLOWED_ORIGINS if origin.strip()]
logger.info("CORS allowed origins: %s", cors_origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next: Any) -> Any:
    """Log all HTTP requests with timing information and structured logging."""
    start_time = time.time()
    request_id = str(time.time()).replace(".", "")
    
    # Log incoming request
    logger.info(
        "REQUEST",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "client": request.client.host if request.client else "unknown",
        }
    )
    
    try:
        response = await call_next(request)
    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(
            "REQUEST_FAILED",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "error": str(e),
                "elapsed_s": round(elapsed, 3),
            },
            exc_info=True,
        )
        raise
    
    elapsed = time.time() - start_time
    logger.info(
        "RESPONSE",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
            "elapsed_s": round(elapsed, 3),
        }
    )
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle HTTP exceptions with detailed logging."""
    logger.warning(
        "HTTP_ERROR",
        extra={
            "status": exc.status_code,
            "detail": exc.detail,
            "path": request.url.path,
        }
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error_code": f"HTTP_{exc.status_code}"},
    )


@app.exception_handler(FileNotFoundError)
async def file_not_found_handler(request: Request, exc: FileNotFoundError) -> JSONResponse:
    """Handle missing file errors."""
    logger.warning("FILE_NOT_FOUND: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "File not found", "error_code": "FILE_NOT_FOUND"},
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    """Handle value/validation errors."""
    logger.warning("VALUE_ERROR: %s", exc)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": str(exc), "error_code": "INVALID_VALUE"},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all unexpected exceptions with comprehensive logging."""
    logger.error(
        "UNHANDLED_EXCEPTION",
        extra={
            "exception_type": type(exc).__name__,
            "path": request.url.path,
            "method": request.method,
        },
        exc_info=True,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error. Please check logs for details.",
            "error_code": "INTERNAL_SERVER_ERROR"
        },
    )


# ─── Health Check ──────────────────────────────────────────────────────────

@app.get("/", tags=["System"])
async def root() -> dict[str, str]:
    """Provide a concise API discovery response."""
    return {
        "name": "Bharat Climate Sentinel",
        "description": "FastAPI climate intelligence REST service",
        "documentation": "/docs",
        "health": "/health",
        "temperature_status": "/temperature/models",
        "data_sources": "/sources/status",
    }


@app.get("/sources/status", tags=["System"])
async def source_status() -> dict[str, Any]:
    """Report data source provenance and live-adapter availability."""
    return get_source_status()

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """Check the health status of all system services.

    Returns:
        HealthResponse with service status information.
    """
    try:
        vs = get_vector_store()
        rag_status = f"ok ({vs.collection_count()} docs)"
    except Exception as exc:
        rag_status = f"degraded ({type(exc).__name__})"

    temperature_status = _temperature_service.status()
    temperature_status_text = (
        "ok" if temperature_status["available"] else "degraded (model unavailable)"
    )
    return HealthResponse(
        status="healthy" if rag_status.startswith("ok") and temperature_status["available"] else "degraded",
        version="2.1.0",
        services={
            "dip_engine": "ok",
            "rag_engine": rag_status,
            "enso_engine": "ok",
            "geospatial_engine": "ok",
            "decision_engine": "ok",
            "temperature_model": temperature_status_text,
        },
    )


@app.get("/temperature/models", tags=["Temperature"])
async def temperature_model_status() -> dict[str, Any]:
    """Report availability and metadata of the external Kaggle temperature models."""
    return _temperature_service.status()


@app.post(
    "/temperature/predict",
    response_model=TemperaturePredictionResponse,
    tags=["Temperature"],
)
async def predict_temperature(
    request: TemperaturePredictionRequest,
) -> TemperaturePredictionResponse:
    """Generate an experimental next-day Tmax/Tmin prediction."""
    try:
        result = _temperature_service.predict(
            target_date=request.target_date,
            latitude=request.latitude,
            longitude=request.longitude,
            tmax_c=request.tmax_c,
            tmin_c=request.tmin_c,
            tmax_lag1=request.tmax_lag1,
            tmin_lag1=request.tmin_lag1,
        )
        return TemperaturePredictionResponse(
            target_date=request.target_date,
            latitude=request.latitude,
            longitude=request.longitude,
            tmax_c=result.tmax_c,
            tmin_c=result.tmin_c,
        )
    except (ValueError, TemperatureModelError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    except Exception as exc:
        logger.error("TEMPERATURE_PREDICTION_FAILED: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Temperature model unavailable: {exc}",
        )


# ─── Hazard Detection Endpoints ────────────────────────────────────────────

@app.post("/heatwave", response_model=DIPResult, tags=["Hazard Detection"])
async def detect_heatwave_endpoint(request: HazardImageRequest) -> DIPResult:
    """Detect heatwave indicators in a satellite thermal image.

    Analyses brightness temperature distribution, thermal gradients,
    and red-channel intensity to identify extreme heat zones.

    Args:
        request: HazardImageRequest with image_path and optional district.

    Returns:
        DIPResult with hazard classification, confidence, risk score, and analysis.

    Raises:
        HTTPException: If image path is invalid or inaccessible.
    """
    logger.info("HEATWAVE_DETECTION — image: %s, district: %s", request.image_path, request.district)
    
    # Validate image path
    path = _validate_image_path(request.image_path)
    
    try:
        result = detect_heatwave(str(path))
        logger.info("HEATWAVE_DETECTION_OK — confidence: %.2f", result.get("confidence", 0))
        return DIPResult(**result)
    except Exception as e:
        logger.error("HEATWAVE_DETECTION_FAILED: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Heatwave detection failed: {str(e)}"
        )


@app.post("/drought", response_model=DIPResult, tags=["Hazard Detection"])
async def detect_drought_endpoint(request: HazardImageRequest) -> DIPResult:
    """Detect drought indicators in a satellite vegetation image.

    Computes NDVI proxy from RGB channels to assess vegetation stress,
    bare soil exposure, and land surface desiccation.

    Args:
        request: HazardImageRequest with image_path and optional district.

    Returns:
        DIPResult with drought classification, confidence, risk score, and NDVI analysis.

    Raises:
        HTTPException: If image path is invalid or inaccessible.
    """
    logger.info("DROUGHT_DETECTION — image: %s, district: %s", request.image_path, request.district)
    
    path = _validate_image_path(request.image_path)
    
    try:
        result = detect_drought(str(path))
        logger.info("DROUGHT_DETECTION_OK — confidence: %.2f", result.get("confidence", 0))
        return DIPResult(**result)
    except Exception as e:
        logger.error("DROUGHT_DETECTION_FAILED: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Drought detection failed: {str(e)}"
        )


@app.post("/flood", response_model=DIPResult, tags=["Hazard Detection"])
async def detect_flood_endpoint(request: HazardImageRequest) -> DIPResult:
    """Detect flood inundation in a satellite image.

    Uses water body segmentation via blue-channel intensity, HSV-based water mask,
    NDWI proxy, and morphological analysis to identify inundated areas.

    Args:
        request: HazardImageRequest with image_path and optional district.

    Returns:
        DIPResult with flood classification, confidence, risk score, and inundation analysis.

    Raises:
        HTTPException: If image path is invalid or inaccessible.
    """
    logger.info("FLOOD_DETECTION — image: %s, district: %s", request.image_path, request.district)
    
    path = _validate_image_path(request.image_path)
    
    try:
        result = detect_flood(str(path))
        logger.info("FLOOD_DETECTION_OK — confidence: %.2f", result.get("confidence", 0))
        return DIPResult(**result)
    except Exception as e:
        logger.error("FLOOD_DETECTION_FAILED: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Flood detection failed: {str(e)}"
        )


@app.post("/cyclone", response_model=DIPResult, tags=["Hazard Detection"])
async def detect_cyclone_endpoint(request: HazardImageRequest) -> DIPResult:
    """Detect cyclone spiral structure in a satellite cloud image.

    Applies Hough circle transform for eye detection, radial brightness profiling,
    and rotational symmetry analysis to identify cyclonic circulation patterns.

    Args:
        request: HazardImageRequest with image_path and optional district.

    Returns:
        DIPResult with cyclone classification, confidence, risk score, and cloud analysis.

    Raises:
        HTTPException: If image path is invalid or inaccessible.
    """
    logger.info("CYCLONE_DETECTION — image: %s, district: %s", request.image_path, request.district)
    
    path = _validate_image_path(request.image_path)
    
    try:
        result = detect_cyclone(str(path))
        logger.info("CYCLONE_DETECTION_OK — confidence: %.2f", result.get("confidence", 0))
        return DIPResult(**result)
    except Exception as e:
        logger.error("CYCLONE_DETECTION_FAILED: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cyclone detection failed: {str(e)}"
        )


# ─── ENSO Endpoint ─────────────────────────────────────────────────────────

@app.get("/enso", response_model=ENSOResult, tags=["ENSO"])
async def get_enso_endpoint() -> ENSOResult:
    """Retrieve the current ENSO phase classification from NOAA ONI data.

    Reads the ENSO CSV file and returns the most recent phase:
    EL_NINO (ONI > +0.5), LA_NINA (ONI < -0.5), or NORMAL.

    Returns:
        ENSOResult with phase, ONI value, year, and monsoon impact description.
    """
    logger.info("GET /enso")
    result = get_current_enso()
    return ENSOResult(**result)


# ─── History Endpoint ──────────────────────────────────────────────────────

@app.post("/history", response_model=list[HistoricalEvent], tags=["RAG"])
async def retrieve_history_endpoint(request: HistoryRequest) -> list[HistoricalEvent]:
    """Retrieve relevant historical climate events using semantic search.

    Queries the ChromaDB vector store with the provided natural language query
    and returns the most semantically similar historical event chunks.

    Args:
        request: HistoryRequest with query, n_results, and optional event_type filter.

    Returns:
        List of HistoricalEvent results with text, metadata, and similarity scores.

    Raises:
        HTTPException: If retrieval fails or query is invalid.
    """
    if not request.query or not request.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query cannot be empty"
        )
    
    logger.info("HISTORY_SEARCH — query: '%s', n_results: %d, event_type: %s", 
                request.query, request.n_results, request.event_type)
    
    try:
        vs = get_vector_store()
        results = vs.search(
            query=request.query,
            n_results=request.n_results,
            event_type_filter=request.event_type,
        )
        logger.info("HISTORY_SEARCH_OK — found: %d results", len(results))
        return [HistoricalEvent(**r) for r in results]
    except Exception as e:
        logger.error("HISTORY_SEARCH_FAILED: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Historical event retrieval failed: {str(e)}"
        )


@app.post("/advisory", response_model=AdvisoryResult, tags=["Advisory"])
async def generate_advisory_endpoint(request: AdvisoryRequest) -> AdvisoryResult:
    """Generate a comprehensive multi-source climate risk advisory.

    Fuses DIP image analysis, ENSO phase, geospatial district risk,
    and RAG historical retrieval to produce a structured alert with
    recommended actions.

    Args:
        request: AdvisoryRequest with image_path, hazard_type, district, and optional query.

    Returns:
        AdvisoryResult with alert level, all component results, and advisory text.

    Raises:
        HTTPException: If advisory generation fails or inputs are invalid.
    """
    # Validate inputs
    if request.hazard_type.lower() not in HAZARD_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid hazard type. Must be one of: {', '.join(HAZARD_TYPES)}"
        )
    
    if not request.district or not request.district.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="District name cannot be empty"
        )
    
    # Validate image path
    path = _validate_image_path(request.image_path)
    
    logger.info(
        "ADVISORY_GENERATION — hazard: %s, district: %s, image: %s",
        request.hazard_type,
        request.district,
        request.image_path,
    )

    try:
        # 1. DIP Analysis
        dip_fn_map = {
            "heatwave": detect_heatwave,
            "drought": detect_drought,
            "flood": detect_flood,
            "cyclone": detect_cyclone,
        }
        dip_raw = dip_fn_map[request.hazard_type.lower()](str(path))
        dip_result = DIPResult(**dip_raw)
        logger.info("DIP_ANALYSIS_OK — confidence: %.2f", dip_result.confidence)

        # 2. ENSO Classification
        enso_raw = get_current_enso()
        enso_result = ENSOResult(**enso_raw)
        logger.info("ENSO_ANALYSIS_OK — phase: %s", enso_result.phase)

        # 3. Geospatial Risk
        geo_raw = get_district_risk(request.district, request.hazard_type)
        geo_result = GeospatialResult(**geo_raw)
        logger.info("GEOSPATIAL_ANALYSIS_OK — risk_level: %s", geo_result.risk_level)

        # 4. RAG Historical Retrieval
        rag_query = request.query or f"{request.hazard_type} India {request.district}"
        vs = get_vector_store()
        history_raw = vs.search(rag_query, n_results=3)
        historical_events = [HistoricalEvent(**h) for h in history_raw]
        logger.info("RAG_RETRIEVAL_OK — events: %d", len(historical_events))

        # 5. Decision Engine
        advisory_raw = generate_advisory(
            dip_result=dip_result.model_dump(),
            enso_result=enso_result.model_dump(),
            geo_result=geo_result.model_dump(),
            hazard_type=request.hazard_type,
            district=request.district,
            historical_events=[h.model_dump() for h in historical_events],
        )
        logger.info("ADVISORY_GENERATION_OK — alert_level: %s", advisory_raw["alert_level"])

        return AdvisoryResult(
            district=request.district,
            hazard_type=request.hazard_type.upper(),
            alert_level=advisory_raw["alert_level"],
            dip_result=dip_result,
            enso_result=enso_result,
            geospatial_result=geo_result,
            historical_events=historical_events,
            advisory_text=advisory_raw["advisory_text"],
            recommended_actions=advisory_raw["recommended_actions"],
            risk_score_composite=advisory_raw["risk_score_composite"],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("ADVISORY_GENERATION_FAILED: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Advisory generation failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8000"))
    uvicorn.run("mcp_server.main:app", host=host, port=port, reload=True, log_level="info")