"""
Bharat Climate Sentinel - HR Demonstration Script
Shows all key features of the climate intelligence system
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def print_json(data):
    """Pretty print JSON data"""
    print(json.dumps(data, indent=2))

def demo_health_check():
    """Demonstrate system health check"""
    print_section("1. SYSTEM HEALTH CHECK")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print_json(response.json())
    print("\n✓ All services are operational!")

def demo_enso_classification():
    """Demonstrate ENSO phase detection"""
    print_section("2. ENSO PHASE CLASSIFICATION")
    print("Checking current El Niño Southern Oscillation phase...")
    response = requests.get(f"{BASE_URL}/enso")
    data = response.json()
    print_json(data)
    print(f"\n✓ Current ENSO Phase: {data['phase']}")
    print(f"✓ Oceanic Niño Index (ONI): {data['oni_value']}")

def demo_hazard_detection(hazard_type, image_path):
    """Demonstrate hazard detection from satellite imagery"""
    print_section(f"3. {hazard_type.upper()} DETECTION (Digital Image Processing)")
    print(f"Analyzing satellite image: {image_path}")
    
    payload = {"image_path": image_path}
    response = requests.post(f"{BASE_URL}/{hazard_type}", json=payload, timeout=30)
    data = response.json()
    
    print(f"\nHazard Detected: {data['hazard_detected']}")
    print(f"Classification: {data['classification']}")
    print(f"Confidence: {data['confidence']:.2%}")
    print(f"Risk Score: {data['risk_score']:.2f}/100")
    print("\nImage Analysis Details:")
    print_json(data['analysis'])
    print(f"\n✓ {hazard_type.upper()} detection complete!")

def demo_historical_retrieval():
    """Demonstrate RAG-based historical event retrieval"""
    print_section("4. HISTORICAL EVENT RETRIEVAL (RAG)")
    print("Searching for similar past climate events...")
    
    payload = {
        "query": "severe heatwave in Maharashtra",
        "n_results": 3
    }
    response = requests.post(f"{BASE_URL}/history", json=payload)
    events = response.json()
    
    print(f"\nFound {len(events)} relevant historical events:\n")
    for i, event in enumerate(events, 1):
        print(f"Event {i}:")
        print(f"  Type: {event['metadata']['event_type']}")
        print(f"  Similarity: {event.get('similarity', 0):.2%}")
        print(f"  Text: {event['text'][:150]}...")
        print()
    
    print("✓ Historical context retrieved successfully!")

def demo_comprehensive_advisory():
    """Demonstrate full multi-source advisory generation"""
    print_section("5. COMPREHENSIVE CLIMATE ADVISORY")
    print("Generating multi-source risk advisory...")
    print("Combining: DIP + ENSO + Geospatial + Historical Data\n")
    
    payload = {
        "image_path": "data/sample_images/heatwave_sample.jpg",
        "hazard_type": "HEATWAVE",
        "district": "Maharashtra",
        "query": "heatwave Maharashtra"
    }
    
    response = requests.post(f"{BASE_URL}/advisory", json=payload, timeout=60)
    data = response.json()
    
    print(f"District: {data['district']}")
    print(f"Hazard Type: {data['hazard_type']}")
    print(f"Alert Level: {data['alert_level']}")
    print(f"Composite Risk Score: {data['risk_score_composite']:.1f}/100")
    
    print("\n" + "-"*70)
    print("ADVISORY TEXT:")
    print("-"*70)
    print(data['advisory_text'])
    
    print("\n" + "-"*70)
    print("RECOMMENDED ACTIONS:")
    print("-"*70)
    for i, action in enumerate(data['recommended_actions'], 1):
        print(f"{i}. {action}")
    
    print("\n" + "-"*70)
    print("COMPONENT ANALYSIS:")
    print("-"*70)
    print(f"DIP Confidence: {data['dip_result']['confidence']:.2%}")
    print(f"ENSO Phase: {data['enso_result']['phase']}")
    print(f"Geospatial Risk: {data['geospatial_result']['risk_level']}")
    print(f"Historical Events: {len(data['historical_events'])} retrieved")
    
    print("\n✓ Comprehensive advisory generated successfully!")

def main():
    """Run the complete demonstration"""
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "  BHARAT CLIMATE SENTINEL - LIVE DEMONSTRATION".center(68) + "█")
    print("█" + "  Extreme Climate Intelligence for India".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    try:
        # Wait for server to be ready
        print("\nConnecting to server...")
        time.sleep(1)
        
        # Run demonstrations
        demo_health_check()
        time.sleep(1)
        
        demo_enso_classification()
        time.sleep(1)
        
        demo_hazard_detection("heatwave", "data/sample_images/heatwave_sample.jpg")
        time.sleep(1)
        
        demo_historical_retrieval()
        time.sleep(1)
        
        demo_comprehensive_advisory()
        
        # Summary
        print_section("DEMONSTRATION COMPLETE")
        print("✓ All 5 core features demonstrated successfully!")
        print("\nKey Capabilities Shown:")
        print("  1. System Health Monitoring")
        print("  2. ENSO Phase Classification")
        print("  3. Satellite Image Analysis (DIP)")
        print("  4. Historical Event Retrieval (RAG)")
        print("  5. Multi-Source Advisory Generation")
        print("\nThe system is fully operational and ready for production use!")
        print("\n" + "█"*70 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server!")
        print("Please ensure the server is running:")
        print("  python -m uvicorn mcp_server.main:app --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    main()
