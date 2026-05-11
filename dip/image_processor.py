"""
Digital Image Processing Engine for Bharat Climate Sentinel.

Implements satellite image analysis for heatwave, drought, flood, and cyclone detection
using OpenCV and scikit-image algorithms.
"""

import os
import logging
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image
from skimage import filters, morphology, measure, exposure

logger = logging.getLogger(__name__)

OUTPUT_DIR = Path(os.getenv("OUTPUT_IMAGE_DIR", "reports"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _load_image(image_path: str) -> np.ndarray:
    """Load image from path, converting to RGB numpy array.

    Args:
        image_path: Path to the input image file.

    Returns:
        RGB numpy array.

    Raises:
        FileNotFoundError: If image file does not exist.
        ValueError: If image cannot be loaded.
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    img = cv2.imread(str(path))
    if img is None:
        raise ValueError(f"Could not load image from: {image_path}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def _save_output_image(img_rgb: np.ndarray, prefix: str) -> str:
    """Save processed output image and return its path.

    Args:
        img_rgb: RGB image array to save.
        prefix: Output filename prefix.

    Returns:
        Path string of saved image.
    """
    timestamp = int(time.time())
    filename = f"{prefix}_{timestamp}.png"
    out_path = OUTPUT_DIR / filename
    img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(out_path), img_bgr)
    logger.info("Saved output image: %s", out_path)
    return str(out_path)


def detect_heatwave(image_path: str) -> dict[str, Any]:
    """Detect heatwave indicators in a satellite thermal image.

    Uses brightness temperature analysis, thermal gradient mapping,
    and LST (Land Surface Temperature) anomaly detection.

    Args:
        image_path: Path to satellite thermal or optical image.

    Returns:
        Dictionary with hazard type, confidence, risk_score, analysis, output_image_path.
    """
    logger.info("Running heatwave detection on: %s", image_path)
    try:
        img = _load_image(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        h, w = gray.shape

        # Brightness temperature proxy: high-intensity pixels indicate heat
        mean_brightness = float(np.mean(gray))
        max_brightness = float(np.max(gray))

        # Thermal anomaly: pixels with brightness > mean + 1.5*std
        std_brightness = float(np.std(gray))
        threshold = mean_brightness + 1.5 * std_brightness
        hot_mask = gray > threshold
        hot_pixel_ratio = float(np.sum(hot_mask)) / (h * w)

        # Red channel intensity — thermal cameras often encode heat as red
        red_channel = img[:, :, 0].astype(float)
        red_mean = float(np.mean(red_channel))
        red_hot_mask = red_channel > 200
        red_hot_ratio = float(np.sum(red_hot_mask)) / (h * w)

        # CLAHE enhancement to reveal thermal gradients
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        # Gaussian blur to smooth noise, then Sobel gradient for thermal boundary
        blurred = cv2.GaussianBlur(enhanced, (5, 5), 0)
        sobel_x = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(sobel_x**2 + sobel_y**2)
        mean_gradient = float(np.mean(gradient_magnitude))

        # Heatwave confidence scoring
        brightness_score = min(mean_brightness / 200.0, 1.0)
        hot_pixel_score = min(hot_pixel_ratio * 2.0, 1.0)
        red_score = min(red_hot_ratio * 1.5, 1.0)
        confidence = float(
            0.40 * brightness_score + 0.35 * hot_pixel_score + 0.25 * red_score
        )
        risk_score = float(
            min(confidence * 1.2 + (mean_brightness / 255.0) * 0.3, 1.0)
        )

        # Visualization: overlay heat map on image
        heat_viz = img.copy()
        hot_overlay = np.zeros_like(img)
        hot_overlay[hot_mask] = [255, 80, 0]  # Orange-red for hot zones
        heat_viz = cv2.addWeighted(heat_viz, 0.7, hot_overlay, 0.3, 0)

        # Draw contours of hottest zones
        hot_mask_uint8 = (hot_mask * 255).astype(np.uint8)
        contours, _ = cv2.findContours(hot_mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(heat_viz, contours, -1, (255, 0, 0), 2)

        # Add text annotation
        cv2.putText(
            heat_viz,
            f"HEATWAVE RISK: {risk_score:.2f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )

        out_path = _save_output_image(heat_viz, "heatwave")

        analysis = {
            "mean_brightness": round(mean_brightness, 2),
            "max_brightness": round(max_brightness, 2),
            "std_brightness": round(std_brightness, 2),
            "hot_pixel_ratio": round(hot_pixel_ratio, 4),
            "red_channel_mean": round(red_mean, 2),
            "red_hot_pixel_ratio": round(red_hot_ratio, 4),
            "thermal_gradient_mean": round(mean_gradient, 4),
            "image_size": [h, w],
            "detection_threshold": round(threshold, 2),
            "hot_region_count": len(contours),
        }

        logger.info("Heatwave detection complete. Confidence: %.3f, Risk: %.3f", confidence, risk_score)
        return {
            "classification": "HEATWAVE",
            "hazard_detected": confidence > 0.3,
            "confidence": round(confidence, 4),
            "risk_score": round(risk_score * 100, 4),
            "analysis": analysis,
            "output_image_path": out_path,
        }

    except Exception as e:
        logger.error("Heatwave detection failed: %s", e, exc_info=True)
        raise


def detect_drought(image_path: str) -> dict[str, Any]:
    """Detect drought indicators in a satellite vegetation/optical image.

    Uses NDVI proxy computation from RGB channels, vegetation stress analysis,
    and bare soil exposure detection.

    Args:
        image_path: Path to satellite optical image (RGB or near-infrared proxy).

    Returns:
        Dictionary with hazard type, confidence, risk_score, analysis, output_image_path.
    """
    logger.info("Running drought detection on: %s", image_path)
    try:
        img = _load_image(image_path)
        h, w = img.shape[:2]

        r = img[:, :, 0].astype(float)
        g = img[:, :, 1].astype(float)
        b = img[:, :, 2].astype(float)

        # NDVI proxy from RGB: use green and red channels
        # True NDVI = (NIR - Red) / (NIR + Red)
        # RGB proxy: treat green as NIR proxy
        epsilon = 1e-8
        ndvi_proxy = (g - r) / (g + r + epsilon)
        ndvi_mean = float(np.mean(ndvi_proxy))
        ndvi_std = float(np.std(ndvi_proxy))

        # Vegetation mask: positive NDVI proxy = vegetated area
        veg_mask = ndvi_proxy > 0.1
        veg_ratio = float(np.sum(veg_mask)) / (h * w)

        # Bare soil / stressed vegetation: very low green, high red-brown
        brown_mask = (r > 120) & (g < 100) & (b < 80)
        brown_ratio = float(np.sum(brown_mask)) / (h * w)

        # Soil brightness index: bright, low-saturation = dry soil
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        bright_mask = gray > 180
        bright_ratio = float(np.sum(bright_mask)) / (h * w)

        # Colour saturation analysis — drought reduces vegetation greenness
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        saturation = hsv[:, :, 1].astype(float)
        mean_saturation = float(np.mean(saturation))

        # Drought confidence: low vegetation + high bare soil + low saturation
        low_veg_score = max(0.0, 1.0 - veg_ratio)
        brown_score = min(brown_ratio * 3.0, 1.0)
        saturation_score = max(0.0, 1.0 - mean_saturation / 128.0)
        confidence = float(
            0.35 * low_veg_score + 0.40 * brown_score + 0.25 * saturation_score
        )
        risk_score = float(min(confidence * 1.1 + brown_ratio * 0.4, 1.0))

        # Visualization: colour-map NDVI proxy
        ndvi_norm = ((ndvi_proxy + 1) / 2 * 255).clip(0, 255).astype(np.uint8)
        ndvi_coloured = cv2.applyColorMap(ndvi_norm, cv2.COLORMAP_JET)
        ndvi_rgb = cv2.cvtColor(ndvi_coloured, cv2.COLOR_BGR2RGB)

        # Overlay drought (brown) zones
        drought_viz = cv2.addWeighted(img, 0.5, ndvi_rgb, 0.5, 0)
        drought_overlay = np.zeros_like(img)
        drought_overlay[brown_mask] = [180, 100, 30]
        drought_viz = cv2.addWeighted(drought_viz, 0.75, drought_overlay, 0.25, 0)
        cv2.putText(
            drought_viz,
            f"DROUGHT RISK: {risk_score:.2f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )

        out_path = _save_output_image(drought_viz, "drought")

        analysis = {
            "ndvi_proxy_mean": round(ndvi_mean, 4),
            "ndvi_proxy_std": round(ndvi_std, 4),
            "vegetation_ratio": round(veg_ratio, 4),
            "bare_soil_ratio": round(brown_ratio, 4),
            "bright_area_ratio": round(bright_ratio, 4),
            "mean_saturation": round(mean_saturation, 2),
            "image_size": [h, w],
            "low_vegetation_score": round(low_veg_score, 4),
        }

        logger.info("Drought detection complete. Confidence: %.3f, Risk: %.3f", confidence, risk_score)
        return {
            "classification": "DROUGHT",
            "hazard_detected": confidence > 0.3,
            "confidence": round(confidence, 4),
            "risk_score": round(risk_score * 100, 4),
            "analysis": analysis,
            "output_image_path": out_path,
        }

    except Exception as e:
        logger.error("Drought detection failed: %s", e, exc_info=True)
        raise


def detect_flood(image_path: str) -> dict[str, Any]:
    """Detect flood inundation in a satellite image.

    Uses water body segmentation via blue channel intensity, HSV-based water mask,
    and morphological analysis to identify inundated areas.

    Args:
        image_path: Path to satellite optical or SAR image.

    Returns:
        Dictionary with hazard type, confidence, risk_score, analysis, output_image_path.
    """
    logger.info("Running flood detection on: %s", image_path)
    try:
        img = _load_image(image_path)
        h, w = img.shape[:2]

        r = img[:, :, 0].astype(float)
        g = img[:, :, 1].astype(float)
        b = img[:, :, 2].astype(float)

        # Water detection: blue dominant, dark tones (water absorbs NIR)
        water_mask_blue = (b > r + 15) & (b > g + 10) & (b > 50)

        # HSV-based water: low saturation dark areas OR blue-saturated
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        hue = hsv[:, :, 0].astype(float)
        sat = hsv[:, :, 1].astype(float)
        val = hsv[:, :, 2].astype(float)

        # Blue-green hue range in HSV (hue 85–130 = blue/cyan)
        water_mask_hsv = (hue >= 85) & (hue <= 130) & (sat > 40) & (val > 20)

        # Dark, low-saturation pixels often represent turbid flood water
        dark_water = (val < 80) & (sat < 60)

        combined_water = water_mask_blue | water_mask_hsv
        water_ratio = float(np.sum(combined_water)) / (h * w)

        # Morphological cleanup: remove small noise
        water_uint8 = combined_water.astype(np.uint8)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        water_cleaned = cv2.morphologyEx(water_uint8, cv2.MORPH_OPEN, kernel)
        water_cleaned = cv2.morphologyEx(water_cleaned, cv2.MORPH_CLOSE, kernel)

        # Connected component analysis for flood patches
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(water_cleaned)
        flood_areas = [stats[i, cv2.CC_STAT_AREA] for i in range(1, num_labels)]
        large_water_bodies = [a for a in flood_areas if a > 500]
        largest_water = max(flood_areas) if flood_areas else 0

        # NDWI proxy: (Green - Red) / (Green + Red) — positive = water
        epsilon = 1e-8
        ndwi = (g - r) / (g + r + epsilon)
        ndwi_mean = float(np.mean(ndwi))

        # Flood confidence scoring
        water_score = min(water_ratio * 3.0, 1.0)
        patch_score = min(len(large_water_bodies) / 5.0, 1.0)
        ndwi_score = max(0.0, min(ndwi_mean * 2.0, 1.0))
        confidence = float(0.45 * water_score + 0.30 * patch_score + 0.25 * ndwi_score)
        risk_score = float(min(confidence * 1.15 + water_ratio * 0.3, 1.0))

        # Visualization
        flood_viz = img.copy()
        flood_overlay = np.zeros_like(img)
        flood_overlay[water_cleaned.astype(bool)] = [0, 100, 255]
        flood_viz = cv2.addWeighted(flood_viz, 0.65, flood_overlay, 0.35, 0)
        cv2.putText(
            flood_viz,
            f"FLOOD RISK: {risk_score:.2f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )

        # Draw bounding boxes around large water bodies
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            if area > 500:
                x = stats[i, cv2.CC_STAT_LEFT]
                y = stats[i, cv2.CC_STAT_TOP]
                bw = stats[i, cv2.CC_STAT_WIDTH]
                bh = stats[i, cv2.CC_STAT_HEIGHT]
                cv2.rectangle(flood_viz, (x, y), (x + bw, y + bh), (0, 255, 255), 2)

        out_path = _save_output_image(flood_viz, "flood")

        analysis = {
            "water_pixel_ratio": round(water_ratio, 4),
            "ndwi_mean": round(ndwi_mean, 4),
            "total_water_patches": len(flood_areas),
            "large_water_patches": len(large_water_bodies),
            "largest_water_area_px": int(largest_water),
            "image_size": [h, w],
            "water_score": round(water_score, 4),
        }

        logger.info("Flood detection complete. Confidence: %.3f, Risk: %.3f", confidence, risk_score)
        return {
            "classification": "FLOOD",
            "hazard_detected": confidence > 0.3,
            "confidence": round(confidence, 4),
            "risk_score": round(risk_score * 100, 4),
            "analysis": analysis,
            "output_image_path": out_path,
        }

    except Exception as e:
        logger.error("Flood detection failed: %s", e, exc_info=True)
        raise


def detect_cyclone(image_path: str) -> dict[str, Any]:
    """Detect cyclone spiral structure in a satellite cloud image.

    Uses Hough transform for circular arc detection, logarithmic spiral
    analysis, and cloud band curvature detection.

    Args:
        image_path: Path to satellite infrared or visible cloud image.

    Returns:
        Dictionary with hazard type, confidence, risk_score, analysis, output_image_path.
    """
    logger.info("Running cyclone detection on: %s", image_path)
    try:
        img = _load_image(image_path)
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

        # Cloud detection: bright white/light grey pixels = dense cloud
        cloud_mask = gray > 180
        cloud_ratio = float(np.sum(cloud_mask)) / (h * w)

        # CLAHE enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        # Edge detection for cloud band structure
        edges = cv2.Canny(enhanced, 50, 150)
        edge_density = float(np.sum(edges > 0)) / (h * w)

        # Hough circle detection — cyclone eye often appears as a circular void
        circles = cv2.HoughCircles(
            enhanced,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=min(h, w) // 4,
            param1=50,
            param2=30,
            minRadius=min(h, w) // 10,
            maxRadius=min(h, w) // 2,
        )
        circle_count = 0
        best_circle = None
        if circles is not None:
            circle_count = len(circles[0])
            best_circle = circles[0][0]

        # Spiral signature: analyse radial symmetry around image centre
        cy, cx = h // 2, w // 2
        y_coords, x_coords = np.mgrid[0:h, 0:w]
        dist_from_center = np.sqrt((x_coords - cx) ** 2 + (y_coords - cy) ** 2)
        angle_from_center = np.arctan2(y_coords - cy, x_coords - cx)

        # Compute radial brightness profile — cyclone has dark eye, bright bands
        max_radius = min(h, w) // 2
        radial_bins = 20
        bin_edges = np.linspace(0, max_radius, radial_bins + 1)
        radial_profile = []
        for i in range(radial_bins):
            ring_mask = (dist_from_center >= bin_edges[i]) & (dist_from_center < bin_edges[i + 1])
            if np.sum(ring_mask) > 0:
                radial_profile.append(float(np.mean(gray[ring_mask])))
            else:
                radial_profile.append(0.0)

        # Eye signature: dark center (low brightness) surrounded by bright eyewall
        center_brightness = radial_profile[0] if radial_profile else 128.0
        max_band_brightness = max(radial_profile[1:6]) if len(radial_profile) > 5 else 128.0
        eye_contrast = max_band_brightness - center_brightness

        # Rotational symmetry: variance of cloud in angular sectors
        num_sectors = 8
        sector_means = []
        sector_size = 360 / num_sectors
        for i in range(num_sectors):
            angle_start = np.radians(i * sector_size - 180)
            angle_end = np.radians((i + 1) * sector_size - 180)
            sector_mask = (angle_from_center >= angle_start) & (angle_from_center < angle_end)
            ring_mask = dist_from_center < max_radius
            combined = sector_mask & ring_mask & (gray > 100)
            sector_means.append(float(np.sum(combined)))
        sector_std = float(np.std(sector_means))
        max_sector = max(sector_means) if sector_means else 1.0
        rotational_uniformity = 1.0 - (sector_std / (max_sector + 1e-8))

        # Cyclone confidence
        cloud_score = min(cloud_ratio * 1.5, 1.0)
        eye_score = min(max(eye_contrast / 80.0, 0.0), 1.0)
        circle_score = min(circle_count * 0.3, 1.0)
        symmetry_score = max(rotational_uniformity, 0.0)
        confidence = float(
            0.30 * cloud_score
            + 0.25 * eye_score
            + 0.25 * circle_score
            + 0.20 * symmetry_score
        )
        risk_score = float(min(confidence * 1.2 + cloud_ratio * 0.2, 1.0))

        # Visualization
        cyclone_viz = img.copy()

        # Highlight cloud bands
        cloud_overlay = np.zeros_like(img)
        cloud_overlay[cloud_mask] = [200, 200, 255]
        cyclone_viz = cv2.addWeighted(cyclone_viz, 0.7, cloud_overlay, 0.3, 0)

        # Draw detected circles (potential eyes)
        if circles is not None:
            for c in circles[0]:
                cv2.circle(cyclone_viz, (int(c[0]), int(c[1])), int(c[2]), (255, 165, 0), 3)
                cv2.circle(cyclone_viz, (int(c[0]), int(c[1])), 5, (255, 0, 0), -1)

        # Draw centre marker
        cv2.circle(cyclone_viz, (cx, cy), 8, (0, 255, 0), 2)
        cv2.putText(
            cyclone_viz,
            f"CYCLONE RISK: {risk_score:.2f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )

        out_path = _save_output_image(cyclone_viz, "cyclone")

        analysis = {
            "cloud_pixel_ratio": round(cloud_ratio, 4),
            "edge_density": round(edge_density, 4),
            "circular_structures_detected": circle_count,
            "eye_contrast": round(eye_contrast, 2),
            "rotational_uniformity": round(rotational_uniformity, 4),
            "center_brightness": round(center_brightness, 2),
            "max_eyewall_brightness": round(max_band_brightness, 2),
            "image_size": [h, w],
            "radial_profile": [round(x, 1) for x in radial_profile],
        }

        logger.info("Cyclone detection complete. Confidence: %.3f, Risk: %.3f", confidence, risk_score)
        return {
            "classification": "CYCLONE",
            "hazard_detected": confidence > 0.3,
            "confidence": round(confidence, 4),
            "risk_score": round(risk_score * 100, 4),
            "analysis": analysis,
            "output_image_path": out_path,
        }

    except Exception as e:
        logger.error("Cyclone detection failed: %s", e, exc_info=True)
        raise