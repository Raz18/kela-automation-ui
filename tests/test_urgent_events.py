"""tests/test_urgent_events.py – Urgent Events test suite."""

from __future__ import annotations

import pytest

from tests.pages.dashboard_page import DashboardPage
from tests.utils.helpers import URGENT_EVENT_TYPES, URGENT_EVENT_LABELS


pytestmark = pytest.mark.urgent_events


class TestUrgentEventDialog:

    def test_urgent_event_dialog_opens(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_urgent_event_dialog()
        assert authenticated_dashboard.add_urgent_event_dialog.is_visible()
        assert authenticated_dashboard.urgent_dialog_title.text_content() == "Add Urgent Event"

    def test_urgent_event_dialog_closes_on_cancel(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_urgent_event_dialog()
        authenticated_dashboard.close_urgent_event_dialog()
        authenticated_dashboard.add_urgent_event_dialog.wait_for(state="hidden")
        assert not authenticated_dashboard.add_urgent_event_dialog.is_visible()

    def test_urgent_event_dialog_closes_on_overlay_click(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_urgent_event_dialog()
        authenticated_dashboard.close_urgent_event_dialog_by_overlay()
        authenticated_dashboard.add_urgent_event_dialog.wait_for(state="hidden")
        assert not authenticated_dashboard.add_urgent_event_dialog.is_visible()

    def test_dialog_fields_cleared_on_reopen(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("attack", "10:00 AM", "Desc", is_urgent=True)
        authenticated_dashboard.open_add_urgent_event_dialog()
        assert authenticated_dashboard.urgent_event_type_select.input_value() == ""
        assert authenticated_dashboard.urgent_event_time_input.input_value() == ""
        assert authenticated_dashboard.urgent_event_description_input.input_value() == ""
        assert not authenticated_dashboard.urgent_event_toggle.is_checked()

    def test_urgent_checkbox_can_be_toggled_before_submit(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_urgent_event_dialog()
        authenticated_dashboard.urgent_event_toggle.check()
        assert authenticated_dashboard.urgent_event_toggle.is_checked()
        authenticated_dashboard.urgent_event_toggle.uncheck()
        assert not authenticated_dashboard.urgent_event_toggle.is_checked()

    def test_submit_without_event_type_does_not_add(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_urgent_event_dialog()
        authenticated_dashboard.urgent_event_time_input.fill("5:00 PM")
        authenticated_dashboard.submit_urgent_event()
        assert authenticated_dashboard.add_urgent_event_dialog.is_visible()
        authenticated_dashboard.close_urgent_event_dialog()
        assert authenticated_dashboard.urgent_events_section.count() == 0


class TestAddUrgentEvent:

    @pytest.mark.parametrize("event_type", URGENT_EVENT_TYPES)
    def test_add_each_event_type(self, authenticated_dashboard: DashboardPage, event_type: str):
        authenticated_dashboard.add_urgent_event(event_type, "12:00 PM", f"{event_type} description")
        authenticated_dashboard.should_have_urgent_events(1)
        assert authenticated_dashboard.get_urgent_event_type(0) == URGENT_EVENT_LABELS[event_type]

    def test_add_urgent_event_with_all_fields(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("breach", "9:00 AM", "Full data breach detected", is_urgent=True)
        authenticated_dashboard.should_have_urgent_events(1)
        assert authenticated_dashboard.get_urgent_event_type(0) == "Breach event"
        assert authenticated_dashboard.get_urgent_event_time(0) == "9:00 AM"
        assert authenticated_dashboard.get_urgent_event_description(0) == "Full data breach detected"
        assert authenticated_dashboard.is_urgent_event_marked_urgent(0) is True

    def test_add_urgent_event_with_type_only(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("red")
        authenticated_dashboard.should_have_urgent_events(1)
        assert authenticated_dashboard.get_urgent_event_type(0) == "Red event"
        assert authenticated_dashboard.get_urgent_event_time(0) == "Not specified"
        assert authenticated_dashboard.get_urgent_event_description(0) == "No description"
        assert authenticated_dashboard.is_urgent_event_marked_urgent(0) is False

    def test_add_urgent_event_marked_urgent_has_visual_indicator(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("assault", is_urgent=True)
        assert authenticated_dashboard.is_urgent_event_highlighted_red(0) is True
        assert authenticated_dashboard.get_urgent_event_background_color(0) == "rgb(255, 245, 245)"
        assert authenticated_dashboard.get_urgent_event_border_left_color(0) == "rgb(220, 53, 69)"

    def test_add_non_urgent_event_no_red_class(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("breach", is_urgent=False)
        assert authenticated_dashboard.is_urgent_event_marked_urgent(0) is False
        assert authenticated_dashboard.is_urgent_event_highlighted_red(0) is False
        assert authenticated_dashboard.get_urgent_event_background_color(0) == "rgb(255, 255, 255)"
        assert authenticated_dashboard.get_urgent_event_border_left_color(0) == "rgb(108, 117, 125)"

    def test_add_multiple_urgent_events_newest_first(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("attack", description="First")
        authenticated_dashboard.add_urgent_event("breach", description="Second")
        authenticated_dashboard.add_urgent_event("red", description="Third")
        authenticated_dashboard.should_have_urgent_events(3)
        assert authenticated_dashboard.get_urgent_event_type(0) == "Red event"
        assert authenticated_dashboard.get_urgent_event_type(1) == "Breach event"
        assert authenticated_dashboard.get_urgent_event_type(2) == "Attack event"


class TestDeleteUrgentEvent:

    def test_delete_single_urgent_event(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("attack")
        authenticated_dashboard.should_have_urgent_events(1)
        authenticated_dashboard.delete_urgent_event(0)
        authenticated_dashboard.wait_for_count(authenticated_dashboard.urgent_events_section, 0)
        assert authenticated_dashboard.urgent_events_section.count() == 0

    def test_delete_one_of_multiple_urgent_events(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("attack", description="Keep this")
        authenticated_dashboard.add_urgent_event("breach", description="Delete this")
        authenticated_dashboard.should_have_urgent_events(2)
        authenticated_dashboard.delete_urgent_event(0)
        authenticated_dashboard.should_have_urgent_events(1)
        assert authenticated_dashboard.get_urgent_event_type(0) == "Attack event"


class TestUrgentEventPersistence:

    def test_urgent_event_persists_after_reload(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_urgent_event("red", "5:00 PM", "Persist test", is_urgent=True)
        authenticated_dashboard.reload()
        authenticated_dashboard.should_have_urgent_events(1)
        assert authenticated_dashboard.get_urgent_event_type(0) == "Red event"
        assert authenticated_dashboard.is_urgent_event_marked_urgent(0) is True
