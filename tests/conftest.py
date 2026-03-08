"""Shared pytest fixtures for the Kela UI automation suite."""

from __future__ import annotations

from pathlib import Path

# Ensure the HTML report parent exists before pytest-html writes the file.
Path(__file__).resolve().parent.joinpath("reports").mkdir(parents=True, exist_ok=True)

from typing import Dict, List

import pytest
from playwright.sync_api import Page

from tests.config import settings
from tests.pages.dashboard_page import DashboardPage
from tests.pages.login_page import LoginPage


# ================================================================
# Test execution order
# ================================================================
_MODULE_ORDER = [
    "test_login",
    "test_dashboard_tasks",
    "test_urgent_events",
    "test_events_history",
]


def pytest_collection_modifyitems(items: List[pytest.Item]) -> None:
    """Sort collected tests so suites run in logical dependency order."""
    module_index = {name: i for i, name in enumerate(_MODULE_ORDER)}
    items.sort(key=lambda item: module_index.get(item.module.__name__.rsplit(".", 1)[-1], 999))


# ================================================================
# pytest-playwright fixture overrides
# ================================================================
@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: Dict) -> Dict:
    """Merge project-level slow_mo into the launch args."""
    return {**browser_type_launch_args, "slow_mo": settings.SLOW_MO}


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: Dict) -> Dict:
    """Set the default viewport for every browser context."""
    return {
        **browser_context_args,
        "viewport": {"width": settings.VIEWPORT_WIDTH, "height": settings.VIEWPORT_HEIGHT},
    }


# ================================================================
# Page-object fixtures
# ================================================================
@pytest.fixture()
def login_page(page: Page) -> LoginPage:
    """Return the login page object bound to the current page."""
    return LoginPage(page)


@pytest.fixture()
def dashboard_page(page: Page) -> DashboardPage:
    """Return the dashboard page object bound to the current page."""
    return DashboardPage(page)


@pytest.fixture()
def authenticated_dashboard(page: Page, dashboard_page: DashboardPage) -> DashboardPage:
    """
    Log in by injecting the auth state directly into the browser context, 
    bypassing the UI login flow for speed and isolation.
    """
    #  Injecting localStorage item before the page's JavaScript executes
    page.context.add_init_script(
        f"window.localStorage.setItem('authUser', '{settings.DEFAULT_USERNAME}');"
    )
    
    # Navigating straight to the protected route
    dashboard_page.navigate("/dashboard")
    dashboard_page.should_be_visible()
    
    return dashboard_page