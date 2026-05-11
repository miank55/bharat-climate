"""
Grad-CAM Explainability for HazardNet

Provides visual explanations of model predictions using Gradient-weighted Class Activation Maps.
Helps understand which image regions contribute most to hazard detection decisions.
"""

import logging
from typing import Optional, Tuple

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

logger = logging.getLogger(__name__)


class GradCAM:
    """Gradient-weighted Class Activation Maps for model interpretability."""

    def __init__(self, model: torch.nn.Module, target_layers: list):
        """Initialize Grad-CAM.

        Args:
            model: PyTorch model.
            target_layers: List of layer names to compute activations from.
        """
        self.model = model
        self.target_layers = target_layers
        self.gradients = {}
        self.activations = {}
        self._register_hooks()

    def _register_hooks(self):
        """Register forward and backward hooks on target layers."""

        def forward_hook(name):
            def hook(module, input, output):
                self.activations[name] = output.detach()
            return hook

        def backward_hook(name):
            def hook(module, grad_input, grad_output):
                self.gradients[name] = grad_output[0].detach()
            return hook

        for name, module in self.model.named_modules():
            if any(target in name for target in self.target_layers):
                module.register_forward_hook(forward_hook(name))
                module.register_backward_hook(backward_hook(name))

    def generate_cam(
        self,
        input_tensor: torch.Tensor,
        target_class: int,
        layer_name: Optional[str] = None,
    ) -> np.ndarray:
        """Generate Grad-CAM heatmap for a given input and class.

        Args:
            input_tensor: Input tensor of shape (1, 3, H, W).
            target_class: Target class index for which to generate CAM.
            layer_name: Specific layer name to use (if None, uses last).

        Returns:
            Heatmap of shape (H, W) with values in [0, 1].
        """
        # Forward pass
        output = self.model(input_tensor)
        self.model.zero_grad()

        # Backward pass for target class
        target_score = output[0, target_class]
        target_score.backward(retain_graph=True)

        # Use last target layer if not specified
        if layer_name is None:
            layer_name = self.target_layers[-1]

        # Get gradients and activations
        gradients = self.gradients.get(layer_name)
        activations = self.activations.get(layer_name)

        if gradients is None or activations is None:
            logger.warning("Could not find gradients or activations for %s", layer_name)
            return np.zeros((input_tensor.shape[-2], input_tensor.shape[-1]))

        # Compute weights
        weights = torch.mean(gradients, dim=(2, 3), keepdim=True)

        # Weighted combination of activations
        cam = torch.sum(weights * activations, dim=1, keepdim=True)
        cam = F.relu(cam)

        # Normalize
        cam_min = cam.min()
        cam_max = cam.max()
        if cam_max > cam_min:
            cam = (cam - cam_min) / (cam_max - cam_min)
        else:
            cam = torch.zeros_like(cam)

        # Resize to input size
        cam = F.interpolate(
            cam,
            size=input_tensor.shape[-2:],
            mode="bilinear",
            align_corners=False,
        )

        return cam[0, 0].cpu().numpy()


def create_grad_cam_overlay(
    image: np.ndarray,
    heatmap: np.ndarray,
    alpha: float = 0.4,
) -> np.ndarray:
    """Create visualization overlay of Grad-CAM on original image.

    Args:
        image: Original image as RGB numpy array (H, W, 3).
        heatmap: Grad-CAM heatmap (H, W) with values in [0, 1].
        alpha: Blending factor for heatmap overlay.

    Returns:
        Overlay image as RGB numpy array (H, W, 3).
    """
    # Normalize heatmap to [0, 255]
    heatmap_uint8 = (heatmap * 255).astype(np.uint8)

    # Apply jet colormap
    heatmap_color = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
    heatmap_color = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)

    # Blend with original image
    overlay = cv2.addWeighted(image, 1 - alpha, heatmap_color, alpha, 0)

    return overlay


def annotate_hotspots(
    image: np.ndarray,
    heatmap: np.ndarray,
    threshold: float = 0.7,
    color: Tuple[int, int, int] = (255, 0, 0),
    thickness: int = 2,
) -> np.ndarray:
    """Annotate high-confidence regions with bounding boxes.

    Args:
        image: Original image as RGB numpy array.
        heatmap: Grad-CAM heatmap (H, W) with values in [0, 1].
        threshold: Heatmap threshold for highlighting.
        color: RGB color for bounding boxes.
        thickness: Line thickness for boxes.

    Returns:
        Annotated image with boxes.
    """
    # Create binary mask
    mask = (heatmap > threshold).astype(np.uint8)

    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Draw bounding boxes
    annotated = image.copy()
    for contour in contours:
        if cv2.contourArea(contour) > 100:  # Filter small noise
            x, y, w, h = cv2.boundingRect(contour)
            # Convert to RGB (cv2 uses BGR)
            annotated = cv2.rectangle(annotated, (x, y), (x + w, y + h), color, thickness)

    return annotated


def generate_explainability_report(
    image_path: str,
    prediction: str,
    confidence: float,
    heatmap: np.ndarray,
    output_path: Optional[str] = None,
) -> dict:
    """Generate comprehensive explainability report.

    Args:
        image_path: Path to input image.
        prediction: Predicted hazard type.
        confidence: Confidence score.
        heatmap: Grad-CAM heatmap.
        output_path: Optional path to save visualization.

    Returns:
        Dictionary with explainability metrics.
    """
    # Compute statistics
    high_confidence_ratio = float(np.sum(heatmap > 0.7) / heatmap.size)
    mean_activation = float(np.mean(heatmap))
    max_activation = float(np.max(heatmap))

    report = {
        "image_path": str(image_path),
        "prediction": prediction,
        "model_confidence": confidence,
        "high_confidence_ratio": round(high_confidence_ratio, 4),
        "mean_activation": round(mean_activation, 4),
        "max_activation": round(max_activation, 4),
        "explanation": f"Model identifies {prediction} with {confidence:.1%} confidence. "
                       f"{high_confidence_ratio:.1%} of image regions show strong activation.",
        "visualization_path": output_path,
    }

    logger.info("Explainability report: %s (confidence: %.2f)", prediction, confidence)
    return report


from typing import Tuple
