"""
Unit tests for Digital Image Processing (DIP) hazard detection functions.

Tests verify:
- Correct return schema (hazard_detected, classification, confidence, risk_score, analysis)
- Risk score is in 0-100 range
- Confidence is in 0-1 range
- Hazard detected is boolean
- Classification is valid hazard type
"""

import tempfile
from pathlib import Path

import cv2
import numpy as np
import pytest

from dip.image_processor import (
    detect_heatwave,
    detect_drought,
    detect_flood,
    detect_cyclone,
)


@pytest.fixture
def sample_image() -> Path:
    """Generate a sample test image and return its path.

    Creates a temporary RGB image with some features.

    Returns:
        Path to temporary test image file.
    """
    # Create a sample 256x256 RGB image
    img = np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8)

    # Add some features for detection (bright area for heatwave, etc.)
    img[50:150, 50:150] = [220, 100, 50]  # Warm color region
    img[200:230, 200:230] = [50, 150, 200]  # Cool color region

    # Save to temporary file
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        cv2.imwrite(tmp.name, img_bgr)
        return Path(tmp.name)


def test_detect_heatwave_schema(sample_image: Path) -> None:
    """Test that detect_heatwave returns correct schema."""
    result = detect_heatwave(str(sample_image))

    # Verify all required fields exist
    assert "hazard_detected" in result
    assert "classification" in result
    assert "confidence" in result
    assert "risk_score" in result
    assert "analysis" in result

    # Verify types
    assert isinstance(result["hazard_detected"], bool)
    assert isinstance(result["classification"], str)
    assert isinstance(result["confidence"], float)
    assert isinstance(result["risk_score"], float)
    assert isinstance(result["analysis"], dict)

    # Verify value ranges
    assert 0 <= result["confidence"] <= 1, f"Confidence must be 0-1, got {result['confidence']}"
    assert 0 <= result["risk_score"] <= 100, f"Risk score must be 0-100, got {result['risk_score']}"
    assert result["classification"] == "HEATWAVE"


def test_detect_drought_schema(sample_image: Path) -> None:
    """Test that detect_drought returns correct schema."""
    result = detect_drought(str(sample_image))

    # Verify all required fields exist
    assert "hazard_detected" in result
    assert "classification" in result
    assert "confidence" in result
    assert "risk_score" in result
    assert "analysis" in result

    # Verify types
    assert isinstance(result["hazard_detected"], bool)
    assert isinstance(result["classification"], str)
    assert isinstance(result["confidence"], float)
    assert isinstance(result["risk_score"], float)
    assert isinstance(result["analysis"], dict)

    # Verify value ranges
    assert 0 <= result["confidence"] <= 1, f"Confidence must be 0-1, got {result['confidence']}"
    assert 0 <= result["risk_score"] <= 100, f"Risk score must be 0-100, got {result['risk_score']}"
    assert result["classification"] == "DROUGHT"


def test_detect_flood_schema(sample_image: Path) -> None:
    """Test that detect_flood returns correct schema."""
    result = detect_flood(str(sample_image))

    # Verify all required fields exist
    assert "hazard_detected" in result
    assert "classification" in result
    assert "confidence" in result
    assert "risk_score" in result
    assert "analysis" in result

    # Verify types
    assert isinstance(result["hazard_detected"], bool)
    assert isinstance(result["classification"], str)
    assert isinstance(result["confidence"], float)
    assert isinstance(result["risk_score"], float)
    assert isinstance(result["analysis"], dict)

    # Verify value ranges
    assert 0 <= result["confidence"] <= 1, f"Confidence must be 0-1, got {result['confidence']}"
    assert 0 <= result["risk_score"] <= 100, f"Risk score must be 0-100, got {result['risk_score']}"
    assert result["classification"] == "FLOOD"


def test_detect_cyclone_schema(sample_image: Path) -> None:
    """Test that detect_cyclone returns correct schema."""
    result = detect_cyclone(str(sample_image))

    # Verify all required fields exist
    assert "hazard_detected" in result
    assert "classification" in result
    assert "confidence" in result
    assert "risk_score" in result
    assert "analysis" in result

    # Verify types
    assert isinstance(result["hazard_detected"], bool)
    assert isinstance(result["classification"], str)
    assert isinstance(result["confidence"], float)
    assert isinstance(result["risk_score"], float)
    assert isinstance(result["analysis"], dict)

    # Verify value ranges
    assert 0 <= result["confidence"] <= 1, f"Confidence must be 0-1, got {result['confidence']}"
    assert 0 <= result["risk_score"] <= 100, f"Risk score must be 0-100, got {result['risk_score']}"
    assert result["classification"] == "CYCLONE"


def test_hazard_detected_boolean_correlation(sample_image: Path) -> None:
    """Test that hazard_detected boolean correlates with confidence threshold."""
    result = detect_heatwave(str(sample_image))

    # hazard_detected should be True if confidence > 0.3, False otherwise
    expected = result["confidence"] > 0.3
    assert result["hazard_detected"] == expected, \
        f"hazard_detected={result['hazard_detected']} should match confidence > 0.3"


def test_analysis_is_dict(sample_image: Path) -> None:
    """Test that analysis field contains detailed information."""
    result = detect_heatwave(str(sample_image))

    # Analysis must be a non-empty dict
    assert isinstance(result["analysis"], dict)
    assert len(result["analysis"]) > 0, "Analysis dict must contain at least one key"


def test_file_not_found_error() -> None:
    """Test that functions raise FileNotFoundError for missing images."""
    with pytest.raises(FileNotFoundError):
        detect_heatwave("/nonexistent/image.jpg")

    with pytest.raises(FileNotFoundError):
        detect_drought("/nonexistent/image.jpg")

    with pytest.raises(FileNotFoundError):
        detect_flood("/nonexistent/image.jpg")

    with pytest.raises(FileNotFoundError):
        detect_cyclone("/nonexistent/image.jpg")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
