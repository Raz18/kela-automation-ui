"""Shared test helpers and lightweight framework utilities."""

from __future__ import annotations

import logging
from uuid import uuid4


def random_string(length: int = 8) -> str:
    """Return a short unique string for test data."""
    return uuid4().hex[:length]


def random_task_name() -> str:
    """Return a unique-looking task name for test data."""
    return f"Task-{random_string(6)}"


def random_description() -> str:
    """Return a random description string for free-text fields."""
    return f"Auto-generated description {random_string(10)}"


# Accepted urgent-event type values in the UI.
URGENT_EVENT_TYPES = ["attack", "assault", "breach", "red"]

URGENT_EVENT_LABELS = {
    "attack": "Attack event",
    "assault": "Assault event",
    "breach": "Breach event",
    "red": "Red event",
}


def setup_logger(name: str | None = None) -> logging.Logger:
    """Return a logger that pytest can capture for terminal and HTML reporting."""
    logger = logging.getLogger(name) if name else logging.getLogger()

    logger.setLevel(logging.INFO)
    return logger