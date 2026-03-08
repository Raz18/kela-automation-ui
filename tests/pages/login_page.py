"""LoginPage – Page Object for the Login screen."""

from __future__ import annotations

from playwright.sync_api import Locator

from tests.config import settings
from tests.pages.base_page import BasePage


class LoginPage(BasePage):
    """Page object that models the login screen."""

    # ── Locators ─────────────────────────────────────────────
    @property
    def page_container(self) -> Locator:
        return self.get_by_testid("login-page")

    @property
    def title(self) -> Locator:
        return self.get_by_testid("login-title")

    @property
    def username_input(self) -> Locator:
        return self.get_by_testid("login-username")

    @property
    def password_input(self) -> Locator:
        return self.get_by_testid("login-password")

    @property
    def submit_button(self) -> Locator:
        return self.get_by_testid("login-submit")

    @property
    def error_message(self) -> Locator:
        return self.get_by_testid("login-error")

    # ── Actions ──────────────────────────────────────────────
    def open(self) -> "LoginPage":
        """Open the login route and return the page object for chaining."""
        self.logger.info("Opening login page")
        self.navigate("/")
        return self

    def enter_username(self, username: str) -> "LoginPage":
        """Fill the username field."""
        self.logger.info(f"Entering username: {username}")
        self.username_input.fill(username)
        return self

    def enter_password(self, password: str) -> "LoginPage":
        """Fill the password field without logging the raw value."""
        self.logger.info("Entering password")
        self.password_input.fill(password)
        return self

    def click_submit(self) -> None:
        """Submit the login form."""
        self.logger.info("Submitting login form")
        self.submit_button.click()

    def login(self, username: str, password: str) -> None:
        """Perform the full login flow with explicit credentials."""
        self.logger.info("Starting login flow")
        self.enter_username(username)
        self.enter_password(password)
        self.click_submit()

    def login_as_default_user(self) -> None:
        """Log in with the default credentials from settings."""
        self.logger.info("Logging in as default user")
        self.login(settings.DEFAULT_USERNAME, settings.DEFAULT_PASSWORD)

    # ── Assertions ───────────────────────────────────────────
    def should_be_visible(self) -> None:
        """Assert that the login page is loaded and visible."""
        self.page_container.wait_for(state="visible")
        assert self._text(self.title) == "Login"

    def should_show_error(self, message: str) -> None:
        """Assert that the expected validation error is shown."""
        self.error_message.wait_for(state="visible")
        assert self._text(self.error_message) == message
