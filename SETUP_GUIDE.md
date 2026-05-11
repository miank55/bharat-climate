# BHARAT CLIMATE SENTINEL — SETUP & USAGE GUIDE

**Extreme Climate Intelligence for India using MCP + RAG + DIP**

---

## QUICK START (Windows)

### Option 1: Automatic Start (Recommended)
```cmd
run_project.bat
```
This will:
- Activate the virtual environment
- Start FastAPI server (localhost:8000)
- Start Streamlit dashboard (localhost:8501)
- Open both in your browser

### Option 2: Manual Start

**Terminal 1 - FastAPI Server:**
```cmd
cd d:\bharat-climate
venv\Scripts\activate
uvicorn mcp_server.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Streamlit Dashboard:**
```cmd
cd d:\bharat-climate
venv\Scripts\activate
streamlit run dashboard/app.py
```

### Option 3: Run Tests
```cmd
cd d:\bharat-climate
venv\Scripts\python.exe test_project.py
```

---

## ACCESS POINTS

| Service | URL | Description |
|---------|-----|-------------|
| FastAPI | http://localhost:8000 | REST API base URL |
| Swagger | http://localhost:8000/docs | Interactive API documentation |
| ReDoc | http://localhost:8000/redoc | Alternative API documentation |
| Dashboard | http://localhost:8501 | Streamlit web interface |

---

## API ENDPOINTS

### Health Check
```
GET /health
```
Returns: `{"status": "healthy", "services": {...}}`

### Hazard Detection

**Heatwave Detection:**
```
POST /heatwave
Body: {"image_path": "path/to/image.jpg", "district": "maharashtra"}
Returns: DIPResult with confidence, risk_score, classification
```

**Drought Detection:**
```
POST /drought
Body: {"image_path": "path/to/image.jpg", "district": "maharashtra"}
Returns: DIPResult
```

**Flood Detection:**
```
POST /flood
Body: {"image_path": "path/to/image.jpg", "district": "bihar"}
Returns: DIPResult
```

**Cyclone Detection:**
```
POST /cyclone
Body: {"image_path": "path/to/image.jpg", "district": "west_bengal"}
Returns: DIPResult
```

### ENSO Classification
```
GET /enso
Returns: {"phase": "NORMAL|EL_NINO|LA_NINA", "oni_value": float, "year": int}
```

### Historical Events Retrieval
```
POST /history
Body: {"query": "heatwave India", "n_results": 5, "event_type": "heatwave"}
Returns: List of HistoricalEvent objects with similarity scores
```

### Comprehensive Advisory
```
POST /advisory
Body: {
  "image_path": "path/to/image.jpg",
  "hazard_type": "heatwave",
  "district": "maharashtra",
  "query": "optional custom query"
}
Returns: AdvisoryResult with alert level, all analyses, and recommendations
```

---

## SAMPLE IMAGES

Pre-generated sample images are available in:
- `data/sample_images/heatwave_sample.jpg`
- `data/sample_images/drought_sample.jpg`
- `data/sample_images/flood_sample.jpg`
- `data/sample_images/cyclone_sample.jpg`

Use these for testing without providing your own images.

---

## PROJECT STRUCTURE

```
d:\bharat-climate/
├── mcp_server/          # FastAPI MCP server
│   ├── main.py          # Main app with all endpoints
│   ├── schemas.py       # Pydantic models
│   └── __init__.py
├── dip/                 # Digital Image Processing
│   ├── image_processor.py  # Heatwave, drought, flood, cyclone detection
│   └── __init__.py
├── rag/                 # Retrieval-Augmented Generation
│   ├── vector_store.py     # ChromaDB management
│   ├── embedder.py         # Sentence transformer embeddings
│   ├── document_loader.py  # Document chunking
│   └── __init__.py
├── utils/               # Utility modules
│   ├── decision_engine.py  # Multi-source advisory fusion
│   ├── enso.py             # ENSO classification
│   ├── geospatial.py       # District risk assessment
│   ├── logger.py           # Logging setup
│   └── __init__.py
├── dashboard/           # Streamlit web interface
│   └── app.py
├── data/
│   ├── reports/         # Climate event documents
│   ├── sample_images/   # Test satellite images
│   ├── enso_oni.csv     # ENSO phase history
│   └── generate_sample_images.py
├── tests/               # Unit tests
│   ├── test_dip.py
│   └── __init__.py
├── models/              # GPU-accelerated models (Phase 3)
│   ├── hazard_net.py
│   ├── grad_cam.py
│   ├── calibration.py
│   └── __init__.py
├── chroma_db/           # Local ChromaDB vector store
├── requirements.txt     # Python dependencies
├── run_project.bat      # Auto-start script
├── test_project.py      # Comprehensive tests
├── startup_check.py     # Quick verification
└── validate_dip_schema.py  # DIP schema validation
```

---

## MODULES

### 1. MCP Server (FastAPI)
- **File:** `mcp_server/main.py`
- **Purpose:** REST API exposing hazard detection tools
- **Features:**
  - CORS security with configurable origins
  - Structured logging with request IDs
  - Path validation and error handling
  - Health check endpoint
  - Vector store auto-initialization

### 2. DIP (Digital Image Processing)
- **File:** `dip/image_processor.py`
- **Functions:**
  - `detect_heatwave()` - Thermal anomaly detection via brightness analysis
  - `detect_drought()` - Vegetation stress via NDVI proxy
  - `detect_flood()` - Water body segmentation via blue channel
  - `detect_cyclone()` - Spiral structure via Hough transforms
- **Output Schema:**
  ```python
  {
    "hazard_detected": bool,
    "classification": str,
    "confidence": float (0-1),
    "risk_score": float (0-100),
    "analysis": dict
  }
  ```

### 3. RAG (Retrieval-Augmented Generation)
- **Files:** `rag/vector_store.py`, `rag/embedder.py`, `rag/document_loader.py`
- **Database:** ChromaDB (local at `./chroma_db`)
- **Model:** sentence-transformers (all-MiniLM-L6-v2)
- **Features:**
  - Document loading and chunking
  - Semantic search with embedding similarity
  - Metadata filtering
  - Persistent vector store

### 4. ENSO Classification
- **File:** `utils/enso.py`
- **Data:** `data/enso_oni.csv` (ONI index history)
- **Phases:**
  - **EL_NINO**: ONI > +0.5 (warm phase)
  - **LA_NINA**: ONI < -0.5 (cold phase)
  - **NORMAL**: -0.5 ≤ ONI ≤ +0.5 (neutral)
- **Impact:** Monsoon pattern classification for India

### 5. Geospatial Analysis
- **File:** `utils/geospatial.py`
- **Supported Districts:**
  - Maharashtra (high heatwave/drought risk)
  - Bihar (high flood risk)
  - Tamil Nadu (high heatwave/drought/cyclone risk)
  - West Bengal (high flood/cyclone risk)
  - Default (baseline risk profiles)
- **Output:** Risk level (LOW/MEDIUM/HIGH), vulnerability score, historical frequency

### 6. Decision Engine
- **File:** `utils/decision_engine.py`
- **Fusion:** Combines DIP + ENSO + Geospatial + RAG
- **Alert Levels:** GREEN (low) → YELLOW (moderate) → ORANGE (high) → RED (extreme)
- **Output:** Advisory text + recommended actions

### 7. Dashboard (Streamlit)
- **File:** `dashboard/app.py`
- **Features:**
  - Image upload & preview
  - Hazard type selection
  - District selection
  - DIP analysis execution
  - RAG historical retrieval
  - ENSO phase display
  - Risk visualization
  - Confidence bars & charts

---

## ENVIRONMENT SETUP

### Prerequisites
- Windows 10+
- Python 3.10.10
- Intel i5 or better
- 16GB RAM
- RTX 3050 GPU (recommended but not required)

### First-Time Setup
```cmd
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Generate sample images
python data/generate_sample_images.py

# Verify setup
python test_project.py
```

### Configuration (Optional)
Create or edit `.env`:
```
# Server
MCP_HOST=0.0.0.0
MCP_PORT=8000

# Paths
REPORTS_DIR=data/reports
OUTPUT_IMAGE_DIR=reports
ENSO_DATA_FILE=data/enso_oni.csv
CHROMA_PERSIST_DIR=./chroma_db

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Logging
LOG_LEVEL=INFO
```

---

## TESTING

### Run All Tests
```cmd
python test_project.py
```
Tests:
1. Module imports
2. FastAPI application
3. DIP functions (4 detectors)
4. RAG pipeline
5. ENSO classification
6. Geospatial module
7. Dashboard dependencies

### Run DIP-Specific Tests
```cmd
pytest tests/test_dip.py -v
```

### Validate DIP Schema
```cmd
python validate_dip_schema.py
```

---

## TROUBLESHOOTING

### "Module not found" errors
```cmd
# Make sure __init__.py files exist in all packages
ls mcp_server/__init__.py
ls dip/__init__.py
ls rag/__init__.py
ls utils/__init__.py
ls tests/__init__.py
```

### ChromaDB Telemetry Warnings
These are harmless. The warnings appear because of a ChromaDB version issue:
```
chromadb.telemetry.product.posthog - ERROR - Failed to send telemetry event
```
To suppress, disable telemetry in `.env`:
```
CHROMADB_TELEMETRY=false
```

### "image file could not be read" errors
Ensure image paths are absolute or relative to the project root:
```
✓ Correct: data/sample_images/heatwave_sample.jpg
✗ Incorrect: heatwave_sample.jpg (without data/sample_images)
```

### FastAPI port already in use
Change the port in `.env` or run:
```cmd
uvicorn mcp_server.main:app --port 8001
```

### Dashboard connection errors
Make sure FastAPI is running on port 8000 before starting Streamlit on 8501.

---

## PERFORMANCE NOTES

### DIP Detection Times (CPU - Intel i5)
- Heatwave: 2-5 seconds
- Drought: 2-5 seconds
- Flood: 2-5 seconds
- Cyclone: 3-7 seconds

### With GPU (RTX 3050)
- Expected 25-50x speedup (not yet integrated, planned for Phase 3)

### RAG Search Times
- First search: 1-2 seconds (model loading)
- Subsequent searches: 100-200ms

---

## COMMON WORKFLOWS

### 1. Detect Heatwave in Maharashtra
```bash
curl -X POST http://localhost:8000/heatwave \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "data/sample_images/heatwave_sample.jpg",
    "district": "maharashtra"
  }'
```

### 2. Get Comprehensive Advisory
```bash
curl -X POST http://localhost:8000/advisory \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "data/sample_images/heatwave_sample.jpg",
    "hazard_type": "heatwave",
    "district": "maharashtra",
    "query": "extreme heat India summer"
  }'
```

### 3. Search Historical Events
```bash
curl -X POST http://localhost:8000/history \
  -H "Content-Type: application/json" \
  -d '{
    "query": "heatwave India",
    "n_results": 5,
    "event_type": "heatwave"
  }'
```

### 4. Check Current ENSO Phase
```bash
curl http://localhost:8000/enso
```

---

## ADDITIONAL RESOURCES

### Documentation
- [Phase 1 Audit](docs/PHASE_1_AUDIT.md) - Architecture analysis
- [Phase 2 Refactoring](docs/PHASE_2_REFACTORING.md) - Code improvements
- [Phase 3 GPU Upgrade](docs/PHASE_3_GPU_UPGRADE.md) - Performance enhancements
- [Project Excellence Report](docs/PROJECT_EXCELLENCE_REPORT.md) - Executive summary

### External APIs
- NOAA ENSO Data: https://ggweather.com/enso/oni.htm
- NASA Earth Data: https://earthdata.nasa.gov
- ISRO Bhuvan: https://bhuvan.nrsc.gov.in

---

## LICENSE & CREDITS

**Bharat Climate Sentinel** — A production-ready AI system for climate hazard detection in India

Built with:
- FastAPI
- ChromaDB + Sentence Transformers (RAG)
- OpenCV + scikit-image (DIP)
- PyTorch (GPU acceleration)
- Streamlit (Dashboard)
- Pydantic (Validation)

---

**Last Updated:** May 6, 2026  
**Status:** ✅ Production-Ready  
**Version:** 2.0.0
