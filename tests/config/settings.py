"""Centralized project settings loaded from `tests/.env`."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the tests directory
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=_env_path)


def _get_env(key: str, default: str = "") -> str:
    """Return a string environment value with a safe default."""
    return os.getenv(key, default)


def _get_bool(key: str, default: bool = False) -> bool:
    """Convert a truthy environment value into a boolean."""
    return _get_env(key, str(default)).lower() in ("true", "1", "yes")


def _get_int(key: str, default: int = 0) -> int:
    """Convert an environment value into an integer or fall back to default."""
    try:
        return int(_get_env(key, str(default)))
    except ValueError:
        return default


# ── Application ──────────────────────────────────────────────
BASE_URL: str = _get_env("BASE_URL", "http://localhost:5173").rstrip("/")

# ── Test Credentials ─────────────────────────────────────────
DEFAULT_USERNAME: str = _get_env("DEFAULT_USERNAME", "testuser")
DEFAULT_PASSWORD: str = _get_env("DEFAULT_PASSWORD", "Test1234")

# ── Browser ──────────────────────────────────────────────────
BROWSER: str = _get_env("BROWSER", "chromium")
HEADLESS: bool = _get_bool("HEADLESS", True)
SLOW_MO: int = _get_int("SLOW_MO", 0)
VIEWPORT_WIDTH: int = _get_int("VIEWPORT_WIDTH", 1280)
VIEWPORT_HEIGHT: int = _get_int("VIEWPORT_HEIGHT", 720)

# ── Timeouts ─────────────────────────────────────────────────
DEFAULT_TIMEOUT: int = _get_int("DEFAULT_TIMEOUT", 10_000)
NAVIGATION_TIMEOUT: int = _get_int("NAVIGATION_TIMEOUT", 15_000)

# ── Reporting ────────────────────────────────────────────────
SCREENSHOT_ON_FAILURE: bool = _get_bool("SCREENSHOT_ON_FAILURE", True)
TRACE_ON_FAILURE: bool = _get_bool("TRACE_ON_FAILURE", True)

# ── Derived URLs ─────────────────────────────────────────────
LOGIN_URL: str = f"{BASE_URL}/"
DASHBOARD_URL: str = f"{BASE_URL}/dashboard"
