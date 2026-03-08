"""tests/test_events_history.py – Events History test suite."""

from __future__ import annotations

import pytest

from tests.pages.dashboard_page import DashboardPage
from tests.utils.helpers import random_task_name


pytestmark = pytest.mark.events_history


class TestEventsToggle:

    def test_events_section_hidden_by_default(self, authenticated_dashboard: DashboardPage):
        assert authenticated_dashboard.events_section.count() == 0

    def test_events_toggle_show_and_hide(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.toggle_events_section()
        authenticated_dashboard.events_section.wait_for(state="visible")
        assert authenticated_dashboard.events_section.is_visible()
        authenticated_dashboard.toggle_events_section()
        authenticated_dashboard.wait_for_count(authenticated_dashboard.events_section, 0)
        assert authenticated_dashboard.events_section.count() == 0

    def test_events_section_title(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_events_section()
        assert authenticated_dashboard.events_title.text_content() == "Add History"


class TestEventsContent:

    def test_no_events_message_when_empty(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_events_section()
        assert authenticated_dashboard.no_events_message.is_visible()
        assert authenticated_dashboard.no_events_message.text_content() == "No tasks added yet."

    def test_event_row_created_on_task_add(self, authenticated_dashboard: DashboardPage):
        name = random_task_name()
        authenticated_dashboard.add_task(name)
        authenticated_dashboard.open_events_section()
        assert authenticated_dashboard.get_event_row_count() == 1
        assert f'Task "{name}" added at' in authenticated_dashboard.get_event_row_text(0)

    def test_multiple_events_ordered_newest_first(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_task("Alpha")
        authenticated_dashboard.add_task("Beta")
        authenticated_dashboard.add_task("Gamma")
        authenticated_dashboard.open_events_section()
        assert authenticated_dashboard.get_event_row_count() == 3
        assert 'Task "Gamma"' in authenticated_dashboard.get_event_row_text(0)
        assert 'Task "Beta"' in authenticated_dashboard.get_event_row_text(1)
        assert 'Task "Alpha"' in authenticated_dashboard.get_event_row_text(2)

    def test_event_row_not_created_for_urgent_events(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("attack", description="Test event")
        authenticated_dashboard.open_events_section()
        assert authenticated_dashboard.no_events_message.is_visible()

    def test_deleting_task_does_not_remove_event_row(self, authenticated_dashboard: DashboardPage):
        name = random_task_name()
        authenticated_dashboard.add_task(name)
        authenticated_dashboard.delete_task(0)
        authenticated_dashboard.open_events_section()
        assert authenticated_dashboard.get_event_row_count() == 1
        assert f'Task "{name}"' in authenticated_dashboard.get_event_row_text(0)

    def test_events_persist_after_reload(self, authenticated_dashboard: DashboardPage):
        name = random_task_name()
        authenticated_dashboard.add_task(name)
        authenticated_dashboard.reload()
        authenticated_dashboard.open_events_section()
        assert authenticated_dashboard.get_event_row_count() == 1
        assert f'Task "{name}"' in authenticated_dashboard.get_event_row_text(0)
