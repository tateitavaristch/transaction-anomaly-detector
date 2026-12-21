"""Detector explicável de anomalias transacionais sobre dados sintéticos."""

from .detector import Detector, load_rules
from .evaluate import evaluate, threshold_sweep
from .generator import PATTERNS, generate
from .models import Alert, Transaction, TriggeredRule

__version__ = "0.1.0"
__all__ = [
    "Alert", "Detector", "PATTERNS", "Transaction", "TriggeredRule",
    "evaluate", "generate", "load_rules", "threshold_sweep",
]
