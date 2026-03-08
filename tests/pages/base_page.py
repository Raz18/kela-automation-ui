"""Shared behavior used by all page objects."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from tests.config import settings
from tests.utils.helpers import setup_logger


class BasePage:
    """Base class that centralizes navigation, storage, and wait helpers."""

    def __init__(self, page: Page) -> None:
        """Store the Playwright page and apply project-wide timeouts."""
        self.page = page
        self.logger = setup_logger(self.__class__.__name__)
        self.page.set_default_timeout(settings.DEFAULT_TIMEOUT)
        self.page.set_default_navigation_timeout(settings.NAVIGATION_TIMEOUT)

    @staticmethod
    def _text(locator: Locator) -> str:
        """Return normalized text content from a locator."""
        return (locator.text_content() or "").strip()

    # ============================================================================
    # NAVIGATION
    # ============================================================================

    def navigate(self, path: str = "/") -> None:
        """Open an application route relative to the configured base URL."""
        self.logger.info(f"Navigating to path: {path}")
        self.page.goto(f"{settings.BASE_URL}{path}", wait_until="domcontentloaded")

    def reload(self) -> None:
        """Reload the current page and wait for initial DOM readiness."""
        self.logger.info("Reloading page")
        self.page.reload(wait_until="domcontentloaded")

    # ============================================================================
    # LOCATORS
    # ============================================================================

    def get_by_testid(self, testid: str) -> Locator:
        """Return a locator for a `data-testid` value."""
        return self.page.get_by_test_id(testid)

    # ============================================================================
    # LOCAL STORAGE
    # ============================================================================

    def clear_local_storage(self) -> None:
        """Remove all values from local storage for the current origin."""
        self.logger.info("Clearing local storage")
        self.page.evaluate("() => localStorage.clear()")

    def set_local_storage(self, key: str, value: str) -> None:
        """Set a local storage value without using the UI."""
        self.logger.info(f"Setting local storage key: {key}")
        self.page.evaluate(
            "([k, v]) => localStorage.setItem(k, v)",
            [key, value],
        )

    def get_local_storage(self, key: str) -> str | None:
        """Read a local storage value for the current origin."""
        return self.page.evaluate(
            "(k) => localStorage.getItem(k)",
            key,
        )

    # ============================================================================
    # WAIT HELPERS
    # ============================================================================
    def wait_for_count(
        self,
        locator: Locator,
        count: int,
        timeout_ms: int | None = None,
    ) -> None:
        """Wait until a locator resolves to the expected number of elements."""
        timeout = timeout_ms if timeout_ms is not None else settings.DEFAULT_TIMEOUT
        expect(locator).to_have_count(count, timeout=timeout)
