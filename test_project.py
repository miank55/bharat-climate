"""
Comprehensive test suite for Bharat Climate Sentinel.

Tests all major components:
- API endpoints
- DIP functions
- RAG pipeline
- ENSO classification
- Dashboard imports

Run with: python test_project.py
"""

import sys
import json
import tempfile
from pathlib import Path

import numpy as np
import cv2

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

print("\n" + "="*80)
print("BHARAT CLIMATE SENTINEL — COMPREHENSIVE TEST SUITE")
print("="*80)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 1: Module Imports
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1/7] Testing Module Imports...")
try:
    from mcp_server.main import app
    from mcp_server.schemas import DIPResult, ENSOResult, GeospatialResult, AdvisoryResult
    from dip.image_processor import detect_heatwave, detect_drought, detect_flood, detect_cyclone
    from rag.vector_store import VectorStore
    from rag.embedder import embed_texts, embed_query
    from rag.document_loader import load_and_chunk_all
    from utils.enso import get_current_enso, classify_enso
    from utils.geospatial import get_district_risk, get_all_districts
    from utils.decision_engine import generate_advisory
    from utils.logger import setup_logging
    print("✓ All core modules imported successfully")
except Exception as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 2: FastAPI App
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2/7] Testing FastAPI Application...")
try:
    from fastapi.testclient import TestClient
    client = TestClient(app)
    
    # Test health endpoint
    response = client.get("/health")
    assert response.status_code == 200, f"Health check failed: {response.status_code}"
    health_data = response.json()
    assert "status" in health_data
    assert "services" in health_data
    print(f"✓ FastAPI app working")
    print(f"  - Health status: {health_data.get('status')}")
    print(f"  - Services: {list(health_data.get('services', {}).keys())}")
except Exception as e:
    print(f"✗ FastAPI test failed: {e}")
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 3: DIP Functions
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3/7] Testing DIP Functions...")
try:
    # Create sample image
    img = np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8)
    img[50:150, 50:150] = [220, 100, 50]
    
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        cv2.imwrite(tmp.name, img_bgr)
        temp_image_path = tmp.name
    
    # Test all DIP functions
    dip_functions = [
        ("heatwave", detect_heatwave),
        ("drought", detect_drought),
        ("flood", detect_flood),
        ("cyclone", detect_cyclone),
    ]
    
    for name, func in dip_functions:
        result = func(temp_image_path)
        
        # Validate schema
        dip_result = DIPResult(**result)
        
        assert 0 <= dip_result.confidence <= 1
        assert 0 <= dip_result.risk_score <= 100
        assert isinstance(dip_result.hazard_detected, bool)
        assert dip_result.classification == name.upper()
        
        print(f"✓ {name.capitalize()} detection working")
        print(f"  - Confidence: {dip_result.confidence:.3f}")
        print(f"  - Risk Score: {dip_result.risk_score:.1f}")
    
    # Cleanup
    Path(temp_image_path).unlink()
    
except Exception as e:
    print(f"✗ DIP function test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 4: RAG Pipeline
# ─────────────────────────────────────────────────────────────────────────────
print("\n[4/7] Testing RAG Pipeline...")
try:
    # Test document loading
    chunks = load_and_chunk_all("data/reports", chunk_size=400, overlap=50)
    print(f"✓ Document loader working")
    print(f"  - Chunks loaded: {len(chunks)}")
    
    # Test embeddings
    if chunks:
        texts = [chunk.get("text", "") for chunk in chunks[:3]]
        embeddings = embed_texts(texts)
        print(f"✓ Embeddings generated")
        print(f"  - Shape: {embeddings.shape}")
    
    # Test vector store
    vs = VectorStore()
    doc_count = vs.collection_count()
    print(f"✓ Vector store initialized")
    print(f"  - Documents in store: {doc_count}")
    
    # Test search
    if doc_count > 0:
        results = vs.search("heatwave India", n_results=3)
        print(f"✓ RAG search working")
        print(f"  - Results returned: {len(results)}")
    
except Exception as e:
    print(f"✗ RAG test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 5: ENSO Classification
# ─────────────────────────────────────────────────────────────────────────────
print("\n[5/7] Testing ENSO Module...")
try:
    # Test ENSO classification function
    assert classify_enso(0.8) == "EL_NINO"
    assert classify_enso(-0.8) == "LA_NINA"
    assert classify_enso(0.0) == "NORMAL"
    print(f"✓ ENSO classification working")
    
    # Test current ENSO retrieval
    enso_data = get_current_enso()
    assert "phase" in enso_data
    assert enso_data["phase"] in ["EL_NINO", "LA_NINA", "NORMAL"]
    print(f"✓ ENSO data retrieval working")
    print(f"  - Current phase: {enso_data['phase']}")
    print(f"  - ONI value: {enso_data.get('oni_value', 'N/A')}")
    
except Exception as e:
    print(f"✗ ENSO test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 6: Geospatial Module
# ─────────────────────────────────────────────────────────────────────────────
print("\n[6/7] Testing Geospatial Module...")
try:
    # Test district risk retrieval
    risk_data = get_district_risk("maharashtra", "heatwave")
    assert "risk_level" in risk_data
    assert "vulnerability_score" in risk_data
    print(f"✓ Geospatial risk assessment working")
    print(f"  - Maharashtra heatwave risk: {risk_data['risk_level']}")
    print(f"  - Vulnerability score: {risk_data['vulnerability_score']}")
    
    # Test district listing
    districts = get_all_districts()
    assert len(districts) > 0
    print(f"✓ District retrieval working")
    print(f"  - Districts available: {len(districts)}")
    
except Exception as e:
    print(f"✗ Geospatial test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 7: Dashboard Imports
# ─────────────────────────────────────────────────────────────────────────────
print("\n[7/7] Testing Dashboard Imports...")
try:
    # Check if streamlit components can be imported
    import streamlit as st
    import pandas as pd
    import plotly.express as px
    
    print(f"✓ Dashboard dependencies available")
    print(f"  - Streamlit: OK")
    print(f"  - Pandas: OK")
    print(f"  - Plotly: OK")
    
except ImportError as e:
    print(f"⚠ Optional dashboard dependency missing: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# FINAL SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "="*80)
print("✓ ALL TESTS PASSED")
print("="*80)
print("""
Project is ready for deployment:

1. Start FastAPI server:
   uvicorn mcp_server.main:app --reload --host 0.0.0.0 --port 8000

2. Start Streamlit dashboard (in another terminal):
   streamlit run dashboard/app.py

3. Access endpoints:
   - API: http://localhost:8000
   - Swagger: http://localhost:8000/docs
   - Dashboard: http://localhost:8501

Or use the auto-start script:
   run_project.bat (Windows)

""")
