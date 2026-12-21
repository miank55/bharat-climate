# Bharat Climate Sentinel — Climate Intelligence REST API

**Extreme Climate Intelligence for India using MCP + RAG + DIP + Geospatial AI**

A FastAPI-based climate intelligence REST service for Indian districts. It combines satellite image analysis, historical retrieval, ENSO classification, geospatial risk assessment and experimental temperature prediction.

> This application implements FastAPI REST endpoints. It is **not** currently an MCP protocol server.

## Features

### 🛰️ Digital Image Processing (DIP)
- **Heatwave Detection** — Brightness temperature distribution, thermal gradients, red-channel intensity analysis
- **Drought Detection** — NDVI proxy computation, vegetation stress assessment, bare soil exposure
- **Flood Detection** — Water body segmentation, HSV-based water masking, NDWI proxy, morphological analysis
- **Cyclone Detection** — Hough circle transforms, radial brightness profiling, rotational symmetry analysis

### 📚 Retrieval-Augmented Generation (RAG)
- ChromaDB vector store for semantic search over climate event documents
- Sliding-window document chunking with configurable overlap
- Event type inference from text content
- Semantic similarity scoring for historical event retrieval

### 🌊 ENSO Classification
- Real-time El Niño Southern Oscillation phase detection
- Oceanic Niño Index (ONI) tracking
- Monsoon impact predictions for Indian summer conditions
- Support for EL_NINO, LA_NINA, and NORMAL phases

### 🗺️ Geospatial Risk Assessment
- District-level hazard vulnerability scoring
- Historical frequency tracking per hazard type
- Risk level classification (LOW, MEDIUM, HIGH)
- Extensible district vulnerability database

### ⚠️ Decision Engine
- Multi-source risk score fusion (DIP, ENSO, geospatial, historical)
- Composite alert level generation (GREEN, YELLOW, ORANGE, RED)
- Context-aware advisory text generation
- Hazard-specific recommended actions

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI Server                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ DIP Engine   │  │ RAG Engine   │  │ ENSO Engine  │          │
│  │ (OpenCV)     │  │ (ChromaDB)   │  │ (ONI Data)   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         │                  │                  │                 │
│         └──────────────────┴──────────────────┘                 │
│                        │                                        │
│         ┌──────────────▼──────────────┐                         │
│         │   Decision Engine           │                         │
│         │   (Advisory Generation)     │                         │
│         └──────────────┬──────────────┘                         │
│                        │                                        │
│  ┌──────────────────────────────────────────┐                  │
│  │     Geospatial Risk Assessment           │                  │
│  │     (District Vulnerability DB)          │                  │
│  └──────────────────────────────────────────┘                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites
- Python 3.10+
- pip or conda
- 2GB+ disk space (for ChromaDB and models)

### Setup

1. **Clone or extract the repository:**
   ```bash
   cd bharat-climate
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set environment variables (optional):**
   ```bash
   export MCP_HOST=0.0.0.0
   export MCP_PORT=8000
   export REPORTS_DIR=data/reports
   export CHROMA_PERSIST_DIR=./chroma_db
   ```

## Usage

### Experimental temperature prediction

Set `TEMPERATURE_MODELS_DIR` to the directory containing the existing Kaggle assets:

```bash
TEMPERATURE_MODELS_DIR=D:\Projects\Projects\models\temperature
```

The API exposes `GET /temperature/models` and `POST /temperature/predict`. Both files
remain external to the repository and are loaded read-only. Predictions are
experimental ML outputs, not operational forecasts or guaranteed accuracy estimates.

### Running the Server

```bash
uvicorn mcp_server.main:app --reload --host 0.0.0.0 --port 8000
```

The server will:
1. Initialize ChromaDB vector store
2. Load and chunk documents from `data/reports/`
3. Start FastAPI on `http://0.0.0.0:8000`

### Interactive API Documentation

Visit `http://localhost:8000/docs` for Swagger UI or `http://localhost:8000/redoc` for ReDoc.

### Example Requests

#### Health Check
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "services": {
    "dip_engine": "ok",
    "rag_engine": "ok (4 docs)",
    "enso_engine": "ok",
    "geospatial_engine": "ok",
    "decision_engine": "ok"
  }
}
```

#### Detect Heatwave
```bash
curl -X POST http://localhost:8000/heatwave \
  -H "Content-Type: application/json" \
  -d '{"image_path": "path/to/thermal_image.png"}'
```

#### Get ENSO Phase
```bash
curl http://localhost:8000/enso
```

#### Retrieve Historical Events
```bash
curl -X POST http://localhost:8000/history \
  -H "Content-Type: application/json" \
  -d '{"query": "severe heatwave Maharashtra", "n_results": 5}'
```

#### Generate Comprehensive Advisory
```bash
curl -X POST http://localhost:8000/advisory \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "path/to/image.png",
    "hazard_type": "heatwave",
    "district": "Maharashtra",
    "query": "extreme heat events"
  }'
```

## API Endpoints

### System
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | System health status and service checks |

### Hazard Detection
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/heatwave` | Detect heatwave indicators in thermal imagery |
| POST | `/drought` | Detect drought indicators in vegetation imagery |
| POST | `/flood` | Detect flood inundation in satellite imagery |
| POST | `/cyclone` | Detect cyclone structure in cloud imagery |

### ENSO
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/enso` | Retrieve current ENSO phase and ONI value |

### RAG Retrieval
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/history` | Semantic search for historical climate events |

### Advisory
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/advisory` | Generate multi-source climate risk advisory |

## Project Structure

```
bharat-climate/
├── mcp_server/
│   ├── main.py              # FastAPI application and endpoints
│   └── schemas.py           # Pydantic request/response models
├── dip/
│   └── image_processor.py   # Satellite image analysis algorithms
├── rag/
│   ├── vector_store.py      # ChromaDB management and search
│   ├── document_loader.py   # Document chunking and ingestion
│   └── embedder.py          # Text embedding with sentence-transformers
├── utils/
│   ├── decision_engine.py   # Advisory generation logic
│   ├── enso.py              # ENSO phase classification
│   ├── geospatial.py        # District risk assessment
│   └── logger.py            # Logging configuration
├── data/
│   └── reports/             # Climate event report documents (txt)
├── dashboard/               # Frontend dashboard (optional)
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MCP_HOST` | `0.0.0.0` | Server host binding |
| `MCP_PORT` | `8000` | Server port |
| `REPORTS_DIR` | `data/reports` | Path to climate event reports |
| `CHROMA_PERSIST_DIR` | `./chroma_db` | ChromaDB persistence directory |
| `ENSO_DATA_FILE` | `data/enso_oni.csv` | ENSO ONI data file path |

### Document Ingestion

Place climate event reports in `data/reports/` as `.txt` files. The RAG engine will automatically:
1. Load and parse documents
2. Split into overlapping chunks (400 words, 50-word overlap)
3. Embed using sentence-transformers
4. Store in ChromaDB for semantic search

### District Vulnerability Data

Edit `utils/geospatial.py` to add or modify district profiles. Each district can have custom vulnerability scores and historical frequencies per hazard type.

## Data Formats

### Request: HazardImageRequest
```json
{
  "image_path": "string",
  "district": "string (optional)"
}
```

### Request: AdvisoryRequest
```json
{
  "image_path": "string",
  "hazard_type": "string (heatwave|drought|flood|cyclone)",
  "district": "string",
  "query": "string (optional)"
}
```

### Response: AdvisoryResult
```json
{
  "district": "string",
  "hazard_type": "string",
  "alert_level": "string (GREEN|YELLOW|ORANGE|RED)",
  "risk_score_composite": "float",
  "advisory_text": "string",
  "recommended_actions": ["string"],
  "dip_result": {...},
  "enso_result": {...},
  "geospatial_result": {...},
  "historical_events": [...]
}
```

## Technologies

| Component | Technology |
|-----------|-----------|
| Web Framework | FastAPI, Uvicorn |
| Image Analysis | OpenCV, scikit-image, PIL |
| Vector DB | ChromaDB |
| Embeddings | Sentence-Transformers |
| Schemas | Pydantic v2 |
| Logging | Python logging |
| API Docs | Swagger UI, ReDoc |

## Performance Considerations

- **Image Processing**: ~500ms per hazard detection (depends on image size)
- **RAG Search**: ~100-200ms per query (ChromaDB in-memory search)
- **Advisory Generation**: ~300-500ms (combines all sources)
- **Concurrent Requests**: Default uvicorn worker pool handles ~100 req/s

## Troubleshooting

### ChromaDB Telemetry Errors
```
ERROR - Failed to send telemetry event
```
**Solution**: Harmless warning; ChromaDB telemetry disabled in config.

### Empty Vector Store
```
WARNING - Collection is empty. Run ingest_documents first.
```
**Solution**: Ensure `.txt` files exist in `data/reports/`. Server automatically ingests on startup.

### Image File Not Found
```
FileNotFoundError: Image not found
```
**Solution**: Verify image path is absolute or relative to project root.

## Contributing

1. Add new hazard detection algorithms to `dip/image_processor.py`
2. Extend district profiles in `utils/geospatial.py`
3. Improve advisory logic in `utils/decision_engine.py`
4. Add test documents to `data/reports/`

## License

Apache 2.0

## Contact

For questions or support, refer to project documentation or contact the maintainers.

---

**Last Updated**: May 1, 2026  
**Version**: 1.0.0
