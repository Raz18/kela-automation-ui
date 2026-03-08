"""tests/test_login.py – Login page test suite."""

from __future__ import annotations

import pytest

from tests.config import settings
from tests.pages.login_page import LoginPage
from tests.pages.dashboard_page import DashboardPage


pytestmark = pytest.mark.login


class TestLoginPageUI:
    """Verify login page elements render correctly."""

    def test_login_page_is_displayed(self, login_page: LoginPage):
        login_page.open()
        login_page.should_be_visible()
        assert login_page.username_input.is_visible()
        assert login_page.password_input.is_visible()
        assert login_page.submit_button.is_visible()

    def test_password_field_is_masked(self, login_page: LoginPage):
        login_page.open()
        assert login_page.password_input.get_attribute("type") == "password"


class TestLoginValidation:
    """Negative form validation and error messages."""

    @pytest.mark.parametrize(
        ("username", "password"),
        [
            ("", ""),
            ("", "ValidPass1"),
            ("someuser", ""),
            ("   ", "ValidPass1"),
            ("someuser", "    "),
        ],
        ids=["empty-both", "empty-username", "empty-password", "whitespace-username", "whitespace-password"],
    )
    def test_missing_or_blank_fields_show_error(self, login_page: LoginPage, username: str, password: str):
        login_page.open()
        login_page.login(username, password)
        login_page.should_show_error("Please enter username and password")

    @pytest.mark.parametrize("invalid_password", ["abc", "123"])
    def test_short_password_shows_error(self, login_page: LoginPage, invalid_password: str):
        login_page.open()
        login_page.login("user", invalid_password)
        login_page.should_show_error("Password must be at least 4 characters")

    def test_password_exactly_4_chars_succeeds(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login("user", "1234")
        dashboard_page.should_be_visible()


class TestLoginSuccess:
    """Successful login flows."""

    def test_successful_login_redirects_to_dashboard(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login(settings.DEFAULT_USERNAME, settings.DEFAULT_PASSWORD)
        dashboard_page.should_be_visible()

    def test_username_displayed_on_dashboard_after_login(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login(settings.DEFAULT_USERNAME, settings.DEFAULT_PASSWORD)
        dashboard_page.should_show_username(settings.DEFAULT_USERNAME)

    def test_login_with_special_characters_username(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login("user@#$%!", "ValidPass1")
        dashboard_page.should_be_visible()

    def test_login_stores_user_in_local_storage(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login(settings.DEFAULT_USERNAME, settings.DEFAULT_PASSWORD)
        dashboard_page.should_be_visible()
        assert login_page.get_local_storage("authUser") == settings.DEFAULT_USERNAME

    def test_error_clears_on_successful_login_attempt(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login("user", "ab")
        login_page.should_show_error("Password must be at least 4 characters")
        login_page.login(settings.DEFAULT_USERNAME, settings.DEFAULT_PASSWORD)
        dashboard_page.should_be_visible()


class TestLoginNavigation:
    """Redirect and navigation behaviour."""

    def test_unauthenticated_user_redirected_from_dashboard(self, login_page: LoginPage):
        login_page.navigate("/dashboard")
        login_page.should_be_visible()

    def test_unknown_route_redirects_to_login(self, login_page: LoginPage):
        login_page.navigate("/nonexistent")
        login_page.should_be_visible()

    def test_logout_returns_to_login_page(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login_as_default_user()
        dashboard_page.should_be_visible()
        dashboard_page.logout()
        login_page.page.wait_for_url("**/", timeout=settings.DEFAULT_TIMEOUT)
        login_page.should_be_visible()

    def test_logout_clears_auth_storage(self, login_page: LoginPage, dashboard_page: DashboardPage):
        login_page.open()
        login_page.login_as_default_user()
        dashboard_page.should_be_visible()
        dashboard_page.logout()
        login_page.page.wait_for_url("**/", timeout=settings.DEFAULT_TIMEOUT)
        assert login_page.get_local_storage("authUser") is None