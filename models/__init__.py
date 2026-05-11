"""
Models package for Bharat Climate Sentinel.

Provides GPU-accelerated deep learning models for climate hazard detection.

Main Components:
  - HazardNet: Lightweight CNN for heatwave, drought, flood, cyclone detection
  - GradCAM: Explainability via gradient-weighted class activation maps
  - Calibration: Confidence score calibration (temperature scaling, Platt scaling)
  - Inference: Batching, caching, async pipelines

Usage:
    from models import get_hazard_net, GradCAM
    
    model = get_hazard_net()
    result = model.predict_single("path/to/image.jpg")
    
    results = model.predict_batch(["image1.jpg", "image2.jpg"], batch_size=32)
"""

from models.hazard_net import HazardNet, get_hazard_net, ImageCache
from models.grad_cam import GradCAM, create_grad_cam_overlay, annotate_hotspots
from models.calibration import TemperatureScaler, PlattScaler, ExpectedCalibrationError

__all__ = [
    "HazardNet",
    "get_hazard_net",
    "ImageCache",
    "GradCAM",
    "create_grad_cam_overlay",
    "annotate_hotspots",
    "TemperatureScaler",
    "PlattScaler",
    "ExpectedCalibrationError",
]
