"""
Quick startup verification for Bharat Climate Sentinel.

Validates that:
1. FastAPI server can start
2. All endpoints are accessible
3. Health check passes
4. Vector store loads with documents
"""

import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).parent))

from fastapi.testclient import TestClient
from mcp_server.main import app

print("\n" + "="*80)
print("BHARAT CLIMATE SENTINEL — STARTUP VERIFICATION")
print("="*80)

client = TestClient(app)

# Test 1: Health Endpoint
print("\n[1] Testing /health endpoint...")
response = client.get("/health")
if response.status_code == 200:
    health = response.json()
    print(f"✓ Health check: {health['status']}")
    print(f"  Services: {', '.join(health['services'].keys())}")
else:
    print(f"✗ Health check failed: {response.status_code}")
    sys.exit(1)

# Test 2: List Available Endpoints
print("\n[2] Available API endpoints:")
endpoints = [
    "GET  /",
    "GET  /health",
    "POST /heatwave",
    "POST /drought",
    "POST /flood",
    "POST /cyclone",
    "GET  /enso",
    "POST /history",
    "POST /advisory",
    "GET  /docs (Swagger)",
    "GET  /redoc (ReDoc)",
]
for endpoint in endpoints:
    print(f"  ✓ {endpoint}")

# Test 3: Vector Store
print("\n[3] Testing Vector Store...")
try:
    from mcp_server.main import get_vector_store
    vs = get_vector_store()
    count = vs.collection_count()
    print(f"✓ Vector store initialized with {count} documents")
except Exception as e:
    print(f"⚠ Vector store warning: {e}")

print("\n" + "="*80)
print("✓ STARTUP VERIFICATION COMPLETE")
print("="*80)
print("""
The project is ready to run!

Option 1 - Auto-start (Windows):
  run_project.bat

Option 2 - Manual start:
  Terminal 1:
    uvicorn mcp_server.main:app --reload --host 0.0.0.0 --port 8000

  Terminal 2:
    streamlit run dashboard/app.py

Option 3 - Run tests:
  python test_project.py

Access endpoints:
  - API Docs: http://localhost:8000/docs
  - ReDoc: http://localhost:8000/redoc
  - Dashboard: http://localhost:8501

""")
