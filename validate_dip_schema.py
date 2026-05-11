"""
Validation script to demonstrate DIP functions return correct schema.

This script tests that:
1. DIP functions return DIPResult-compatible dicts
2. Pydantic validation passes
3. /advisory endpoint will work without 500 errors
"""

import tempfile
from pathlib import Path

import cv2
import numpy as np

# Add project to path
import sys
sys.path.insert(0, str(Path(__file__).parent))

from dip.image_processor import (
    detect_heatwave,
    detect_drought,
    detect_flood,
    detect_cyclone,
)
from mcp_server.schemas import DIPResult


def create_sample_image() -> Path:
    """Create a temporary sample test image."""
    img = np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8)
    img[50:150, 50:150] = [220, 100, 50]  # Warm region
    img[200:230, 200:230] = [50, 150, 200]  # Cool region
    
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        cv2.imwrite(tmp.name, img_bgr)
        return Path(tmp.name)


def validate_dip_result(name: str, result: dict) -> bool:
    """Validate that a DIP result matches DIPResult schema."""
    print(f"\n{'='*70}")
    print(f"Testing: {name}")
    print('='*70)
    
    try:
        # Try to instantiate DIPResult (this will validate schema)
        dip_result = DIPResult(**result)
        
        print(f"✓ Schema validation PASSED")
        print(f"  - hazard_detected: {dip_result.hazard_detected} (type: {type(dip_result.hazard_detected).__name__})")
        print(f"  - classification: {dip_result.classification} (type: {type(dip_result.classification).__name__})")
        print(f"  - confidence: {dip_result.confidence} (type: {type(dip_result.confidence).__name__})")
        print(f"  - risk_score: {dip_result.risk_score} (type: {type(dip_result.risk_score).__name__})")
        print(f"  - analysis: {type(dip_result.analysis).__name__} with {len(dip_result.analysis)} keys")
        
        # Verify value ranges
        assert 0 <= dip_result.confidence <= 1, f"Confidence must be 0-1, got {dip_result.confidence}"
        assert 0 <= dip_result.risk_score <= 100, f"Risk score must be 0-100, got {dip_result.risk_score}"
        assert isinstance(dip_result.hazard_detected, bool)
        assert isinstance(dip_result.classification, str)
        
        print(f"✓ Value range validation PASSED")
        print(f"  - confidence in [0, 1]: {dip_result.confidence:.4f}")
        print(f"  - risk_score in [0, 100]: {dip_result.risk_score:.4f}")
        
        return True
    except Exception as e:
        print(f"✗ Schema validation FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run validation tests."""
    print("\n" + "="*70)
    print("Bharat Climate Sentinel — DIP Schema Validation")
    print("="*70)
    
    # Create sample image
    print("\nCreating sample test image...")
    sample_image = create_sample_image()
    print(f"✓ Sample image created at: {sample_image}")
    
    all_passed = True
    
    # Test each detection function
    functions = [
        ("detect_heatwave", detect_heatwave),
        ("detect_drought", detect_drought),
        ("detect_flood", detect_flood),
        ("detect_cyclone", detect_cyclone),
    ]
    
    for func_name, func in functions:
        try:
            result = func(str(sample_image))
            if not validate_dip_result(func_name, result):
                all_passed = False
        except Exception as e:
            print(f"\n✗ Function {func_name} raised exception: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
    
    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print('='*70)
    
    if all_passed:
        print("\n✓ ALL TESTS PASSED")
        print("\nThe DIP functions now return the correct schema:")
        print("  - hazard_detected (bool)")
        print("  - classification (str)")
        print("  - confidence (float 0-1)")
        print("  - risk_score (float 0-100)")
        print("  - analysis (dict)")
        print("\nThe POST /advisory endpoint should now work without validation errors.")
        return 0
    else:
        print("\n✗ SOME TESTS FAILED")
        print("\nPlease review the errors above.")
        return 1


if __name__ == "__main__":
    exit(main())
