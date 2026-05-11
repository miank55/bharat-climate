"""
Confidence Calibration for HazardNet

Adjusts model confidence scores to better reflect true probabilities.
Uses temperature scaling and Platt scaling techniques.
"""

import logging
from typing import Tuple

import numpy as np
import torch
import torch.nn as nn
from scipy.special import expit as sigmoid

logger = logging.getLogger(__name__)


class TemperatureScaler:
    """Temperature scaling for confidence calibration.

    Adjusts softmax output by dividing logits by a learned temperature parameter.
    """

    def __init__(self, device: torch.device = torch.device("cpu")):
        """Initialize temperature scaler.

        Args:
            device: Device to use for tensor operations.
        """
        self.device = device
        self.temperature = nn.Parameter(torch.ones(1, device=device))
        self.is_fitted = False

    def fit(
        self,
        logits: np.ndarray,
        labels: np.ndarray,
        lr: float = 0.01,
        max_iter: int = 100,
    ) -> float:
        """Fit temperature parameter using validation set.

        Args:
            logits: Model logits from validation set (N, C).
            labels: True labels (N,).
            lr: Learning rate for optimization.
            max_iter: Maximum optimization iterations.

        Returns:
            Optimal temperature value.
        """
        logits_tensor = torch.from_numpy(logits).to(self.device)
        labels_tensor = torch.from_numpy(labels).long().to(self.device)

        optimizer = torch.optim.LBFGS(
            [self.temperature],
            lr=lr,
            max_iter=max_iter,
        )

        def closure():
            optimizer.zero_grad()
            scaled_logits = logits_tensor / self.temperature
            loss = nn.functional.cross_entropy(scaled_logits, labels_tensor)
            loss.backward()
            return loss

        optimizer.step(closure)
        self.is_fitted = True

        logger.info("Temperature scaling fitted. T=%.4f", self.temperature.item())
        return float(self.temperature.item())

    def calibrate(self, logits: np.ndarray) -> np.ndarray:
        """Apply temperature scaling to logits.

        Args:
            logits: Model logits (N, C).

        Returns:
            Calibrated logits.
        """
        if not self.is_fitted:
            logger.warning("Temperature scaler not fitted. Returning original logits.")
            return logits

        logits_tensor = torch.from_numpy(logits).to(self.device)
        scaled_logits = logits_tensor / self.temperature
        return scaled_logits.cpu().numpy()

    def calibrate_probabilities(self, logits: np.ndarray) -> np.ndarray:
        """Apply temperature scaling and convert to probabilities.

        Args:
            logits: Model logits (N, C).

        Returns:
            Calibrated probabilities (N, C).
        """
        scaled_logits = self.calibrate(logits)
        return torch.softmax(
            torch.from_numpy(scaled_logits),
            dim=1
        ).numpy()


class PlattScaler:
    """Platt scaling for binary confidence calibration.

    Fits a logistic regression model to calibrate confidence scores.
    """

    def __init__(self):
        """Initialize Platt scaler."""
        self.a = None  # Slope
        self.b = None  # Intercept
        self.is_fitted = False

    def fit(
        self,
        confidences: np.ndarray,
        labels: np.ndarray,
    ) -> Tuple[float, float]:
        """Fit Platt parameters using validation set.

        Args:
            confidences: Model confidence scores (N,) in [0, 1].
            labels: True binary labels (N,).

        Returns:
            Tuple of (slope, intercept).
        """
        # Convert confidences to log-odds
        confidences_clipped = np.clip(confidences, 1e-7, 1 - 1e-7)
        log_odds = np.log(confidences_clipped / (1 - confidences_clipped))

        # Fit logistic regression using least squares
        X = np.column_stack([np.ones_like(log_odds), log_odds])
        y = labels

        # Compute optimal a, b using normal equation
        XtX = X.T @ X
        Xty = X.T @ y
        try:
            params = np.linalg.solve(XtX, Xty)
            self.b = params[0]
            self.a = params[1]
        except np.linalg.LinAlgError:
            logger.warning("Could not fit Platt scaler, using defaults")
            self.a = 1.0
            self.b = 0.0

        self.is_fitted = True
        logger.info("Platt scaling fitted. a=%.4f, b=%.4f", self.a, self.b)
        return float(self.a), float(self.b)

    def calibrate(self, confidences: np.ndarray) -> np.ndarray:
        """Apply Platt scaling to confidence scores.

        Args:
            confidences: Model confidence scores (N,) in [0, 1].

        Returns:
            Calibrated confidence scores (N,).
        """
        if not self.is_fitted:
            logger.warning("Platt scaler not fitted. Returning original confidences.")
            return confidences

        # Apply Platt scaling: 1 / (1 + exp(a*log(p/(1-p)) + b))
        confidences_clipped = np.clip(confidences, 1e-7, 1 - 1e-7)
        log_odds = np.log(confidences_clipped / (1 - confidences_clipped))
        calibrated = sigmoid(self.a * log_odds + self.b)

        return calibrated


class ExpectedCalibrationError:
    """Compute Expected Calibration Error (ECE) metric."""

    @staticmethod
    def compute(
        confidences: np.ndarray,
        predictions: np.ndarray,
        labels: np.ndarray,
        n_bins: int = 10,
    ) -> Tuple[float, dict]:
        """Compute ECE metric.

        Args:
            confidences: Model confidence scores (N,).
            predictions: Predicted labels (N,).
            labels: True labels (N,).
            n_bins: Number of bins for ECE computation.

        Returns:
            Tuple of (ECE value, details dict).
        """
        # Bin predictions
        bin_sums = np.zeros(n_bins)
        bin_true = np.zeros(n_bins)
        bin_total = np.zeros(n_bins)

        for conf, pred, label in zip(confidences, predictions, labels):
            bin_idx = int(conf * (n_bins - 1))
            bin_sums[bin_idx] += conf
            bin_true[bin_idx] += (pred == label)
            bin_total[bin_idx] += 1

        # Compute ECE
        ece = 0.0
        bin_accs = []

        for i in range(n_bins):
            if bin_total[i] > 0:
                avg_conf = bin_sums[i] / bin_total[i]
                avg_acc = bin_true[i] / bin_total[i]
                ece += (bin_total[i] / len(confidences)) * abs(avg_conf - avg_acc)
                bin_accs.append(avg_acc)

        details = {
            "ece": round(ece, 4),
            "n_bins": n_bins,
            "avg_confidence": round(float(np.mean(confidences)), 4),
            "avg_accuracy": round(float(np.mean(predictions == labels)), 4),
        }

        logger.info("Expected Calibration Error: %.4f", ece)
        return ece, details


def create_calibration_plot(
    confidences: np.ndarray,
    predictions: np.ndarray,
    labels: np.ndarray,
    n_bins: int = 10,
) -> dict:
    """Create data for calibration plot (confidence vs accuracy).

    Args:
        confidences: Model confidence scores (N,).
        predictions: Predicted labels (N,).
        labels: True labels (N,).
        n_bins: Number of bins.

    Returns:
        Dictionary with bin centers and accuracies for plotting.
    """
    bin_centers = []
    bin_accs = []
    bin_sizes = []

    for i in range(n_bins):
        bin_start = i / n_bins
        bin_end = (i + 1) / n_bins
        bin_mask = (confidences >= bin_start) & (confidences < bin_end)

        if np.sum(bin_mask) > 0:
            bin_center = (bin_start + bin_end) / 2
            bin_acc = np.mean(predictions[bin_mask] == labels[bin_mask])
            bin_size = np.sum(bin_mask)

            bin_centers.append(bin_center)
            bin_accs.append(bin_acc)
            bin_sizes.append(bin_size)

    return {
        "bin_centers": bin_centers,
        "accuracies": bin_accs,
        "bin_sizes": bin_sizes,
        "note": "Plot: x=confidence bins, y=actual accuracy in each bin",
    }
