"""Script to generate sample test images for DIP module."""

import numpy as np
import cv2
from pathlib import Path

# Create sample_images directory
output_dir = Path(__file__).parent / "sample_images"
output_dir.mkdir(exist_ok=True)

# Generate 4 sample satellite-like images
def generate_heatwave_image():
    """Generate image with warm colors (bright/red dominant)."""
    img = np.zeros((256, 256, 3), dtype=np.uint8)
    # Blue sky background
    img[:128, :] = [135, 206, 235]
    # Warm land with heat signature
    img[128:, :] = [220, 180, 140]
    # Add hot zones (red/orange)
    cv2.rectangle(img, (50, 150), (150, 220), (30, 50, 200), -1)  # BGR format
    cv2.ellipse(img, (200, 200), (40, 40), 0, 0, 360, (0, 100, 255), -1)
    return img

def generate_drought_image():
    """Generate image with brown/dry colors and low vegetation."""
    img = np.zeros((256, 256, 3), dtype=np.uint8)
    # Dry land
    img[:, :] = [140, 120, 80]  # Brown
    # Some vegetation areas (green)
    cv2.rectangle(img, (30, 30), (100, 100), [0, 100, 0], -1)
    cv2.rectangle(img, (180, 180), (230, 230), [0, 80, 0], -1)
    # Bare soil
    cv2.ellipse(img, (128, 128), (60, 40), 45, 0, 360, [100, 100, 100], -1)
    return img

def generate_flood_image():
    """Generate image with water (blue) features."""
    img = np.zeros((256, 256, 3), dtype=np.uint8)
    # Land background (green/brown)
    img[:, :] = [100, 120, 80]
    # Water bodies (blue)
    cv2.rectangle(img, (20, 80), (120, 150), [200, 100, 30], -1)  # BGR water (looks blue)
    cv2.ellipse(img, (180, 100), (50, 40), 0, 0, 360, [180, 120, 50], -1)
    # Rivers
    pts = np.array([[50, 200], [150, 180], [200, 160], [220, 140]], np.int32)
    cv2.polylines(img, [pts], False, [200, 100, 30], 3)
    return img

def generate_cyclone_image():
    """Generate image with cloud patterns and spiral structure."""
    img = np.zeros((256, 256, 3), dtype=np.uint8)
    # Dark sky background
    img[:, :] = [100, 100, 100]
    # Ocean (dark blue)
    img[150:, :] = [80, 100, 120]
    # Cloud bands (white/light gray)
    for i in range(0, 160, 30):
        width = max(10, 150 - i)
        height = max(10, 80 - i // 2)
        cv2.ellipse(img, (128, 128), (width, height), 0, 0, 360, [200, 200, 200], 2)
    # Eye (center)
    cv2.circle(img, (128, 128), 20, [150, 150, 150], -1)
    cv2.circle(img, (128, 128), 20, [255, 255, 255], 2)
    return img

# Generate and save images
images = {
    "heatwave_sample.jpg": generate_heatwave_image(),
    "drought_sample.jpg": generate_drought_image(),
    "flood_sample.jpg": generate_flood_image(),
    "cyclone_sample.jpg": generate_cyclone_image(),
}

for filename, img in images.items():
    filepath = output_dir / filename
    cv2.imwrite(str(filepath), img)
    print(f"Generated: {filepath}")

print(f"\nSample images created in: {output_dir}")
