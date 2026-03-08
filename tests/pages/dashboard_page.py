"""DashboardPage - Page Object for the Dashboard screen."""

from __future__ import annotations

from playwright.sync_api import Locator

from tests.pages.base_page import BasePage


class DashboardPage(BasePage):
    """Encapsulates all dashboard interactions: tasks, urgent events, and events history."""

    def _task_item(self, index: int = 0) -> Locator:
        return self.task_items.nth(index)

    def _urgent_event_item(self, index: int = 0) -> Locator:
        return self.urgent_event_items.nth(index)

    def _event_row(self, index: int = 0) -> Locator:
        return self.event_rows.nth(index)

    # --- Locators: Header ---

    @property
    def page_container(self) -> Locator:
        return self.get_by_testid("dashboard-page")

    @property
    def dashboard_title(self) -> Locator:
        return self.get_by_testid("dashboard-title")

    @property
    def user_display(self) -> Locator:
        return self.get_by_testid("user-display")

    @property
    def logout_button(self) -> Locator:
        return self.get_by_testid("logout-btn")

    # --- Locators: Action Buttons ---

    @property
    def add_task_button(self) -> Locator:
        return self.get_by_testid("add-task-btn")

    @property
    def add_urgent_event_button(self) -> Locator:
        return self.get_by_testid("add-urgent-event-btn")

    @property
    def view_events_button(self) -> Locator:
        return self.get_by_testid("view-events-btn")

    # --- Locators: Add Task Dialog ---

    @property
    def add_task_dialog_overlay(self) -> Locator:
        return self.get_by_testid("add-task-dialog-overlay")

    @property
    def add_task_dialog(self) -> Locator:
        return self.get_by_testid("add-task-dialog")

    @property
    def dialog_title(self) -> Locator:
        return self.get_by_testid("dialog-title")

    @property
    def task_name_input(self) -> Locator:
        return self.get_by_testid("task-name-input")

    @property
    def task_time_input(self) -> Locator:
        return self.get_by_testid("task-time-input")

    @property
    def task_description_input(self) -> Locator:
        return self.get_by_testid("task-description-input")

    @property
    def dialog_cancel_button(self) -> Locator:
        return self.get_by_testid("dialog-cancel-btn")

    @property
    def task_add_button(self) -> Locator:
        return self.get_by_testid("task-add-btn")

    # --- Locators: Add Urgent Event Dialog ---

    @property
    def add_urgent_event_dialog_overlay(self) -> Locator:
        return self.get_by_testid("add-urgent-event-dialog-overlay")

    @property
    def add_urgent_event_dialog(self) -> Locator:
        return self.get_by_testid("add-urgent-event-dialog")

    @property
    def urgent_dialog_title(self) -> Locator:
        return self.get_by_testid("urgent-dialog-title")

    @property
    def urgent_event_type_select(self) -> Locator:
        return self.get_by_testid("urgent-event-type-select")

    @property
    def urgent_event_time_input(self) -> Locator:
        return self.get_by_testid("urgent-event-time-input")

    @property
    def urgent_event_description_input(self) -> Locator:
        return self.get_by_testid("urgent-event-description-input")

    @property
    def urgent_event_toggle(self) -> Locator:
        return self.get_by_testid("urgent-event-toggle")

    @property
    def urgent_dialog_cancel_button(self) -> Locator:
        return self.get_by_testid("urgent-dialog-cancel-btn")

    @property
    def urgent_event_add_button(self) -> Locator:
        return self.get_by_testid("urgent-event-add-btn")

    # --- Locators: Tasks List ---

    @property
    def no_tasks_message(self) -> Locator:
        return self.get_by_testid("no-tasks-message")

    @property
    def task_items(self) -> Locator:
        return self.get_by_testid("task-item")

    # --- Locators: Urgent Events ---

    @property
    def urgent_events_section(self) -> Locator:
        return self.get_by_testid("urgent-events-section")

    @property
    def urgent_event_items(self) -> Locator:
        return self.get_by_testid("urgent-event-item")

    # --- Locators: Events History ---

    @property
    def events_section(self) -> Locator:
        return self.get_by_testid("events-section")

    @property
    def events_title(self) -> Locator:
        return self.get_by_testid("events-title")

    @property
    def no_events_message(self) -> Locator:
        return self.get_by_testid("no-events-message")

    @property
    def event_rows(self) -> Locator:
        return self.get_by_testid("event-row")

    # --- Header Actions ---

    def logout(self) -> None:
        self.logger.info("Logging out")
        self.logout_button.click()

    # --- Task Operations ---

    def open_add_task_dialog(self) -> None:
        self.logger.info("Opening add task dialog")
        self.add_task_button.click()
        self.add_task_dialog.wait_for(state="visible")

    def close_add_task_dialog(self) -> None:
        self.logger.info("Closing add task dialog with cancel button")
        self.dialog_cancel_button.click()

    def close_add_task_dialog_by_overlay(self) -> None:
        """Click the overlay to dismiss. Position offset avoids the centered dialog."""
        self.logger.info("Closing add task dialog via overlay click")
        self.add_task_dialog_overlay.click(position={"x": 5, "y": 5})

    def fill_task_form(self, name: str, time: str = "", description: str = "") -> None:
        self.task_name_input.fill(name)
        if time:
            self.task_time_input.fill(time)
        if description:
            self.task_description_input.fill(description)

    def submit_task(self) -> None:
        self.logger.info("Submitting task form")
        self.task_add_button.click()

    def add_task(self, name: str, time: str = "", description: str = "") -> None:
        """Open dialog, fill form, and submit a new task."""
        self.logger.info(f"Adding task: {name}")
        self.open_add_task_dialog()
        self.fill_task_form(name, time, description)
        self.submit_task()

    def get_task_name(self, index: int = 0) -> str:
        return self._text(self._task_item(index).get_by_test_id("task-name"))

    def get_task_time(self, index: int = 0) -> str:
        return self._text(self._task_item(index).get_by_test_id("task-time"))

    def get_task_description(self, index: int = 0) -> str:
        return self._text(self._task_item(index).get_by_test_id("task-description"))

    def delete_task(self, index: int = 0) -> None:
        self.logger.info(f"Deleting task at index {index}")
        self._task_item(index).get_by_test_id("delete-task-btn").click()

    # --- Urgent Event Operations ---

    def open_add_urgent_event_dialog(self) -> None:
        self.logger.info("Opening add urgent event dialog")
        self.add_urgent_event_button.click()
        self.add_urgent_event_dialog.wait_for(state="visible")

    def close_urgent_event_dialog(self) -> None:
        self.logger.info("Closing urgent event dialog with cancel button")
        self.urgent_dialog_cancel_button.click()

    def close_urgent_event_dialog_by_overlay(self) -> None:
        """Click the overlay to dismiss. Position offset avoids the centered dialog."""
        self.logger.info("Closing urgent event dialog via overlay click")
        self.add_urgent_event_dialog_overlay.click(position={"x": 5, "y": 5})

    def fill_urgent_event_form(
        self, event_type: str, time: str = "", description: str = "", is_urgent: bool = False
    ) -> None:
        self.urgent_event_type_select.select_option(event_type)
        if time:
            self.urgent_event_time_input.fill(time)
        if description:
            self.urgent_event_description_input.fill(description)
        if is_urgent:
            self.urgent_event_toggle.check()

    def submit_urgent_event(self) -> None:
        self.logger.info("Submitting urgent event form")
        self.urgent_event_add_button.click()

    def add_urgent_event(
        self, event_type: str, time: str = "", description: str = "", is_urgent: bool = False
    ) -> None:
        """Open dialog, fill form, and submit a new urgent event."""
        self.logger.info(f"Adding urgent event: {event_type}")
        self.open_add_urgent_event_dialog()
        self.fill_urgent_event_form(event_type, time, description, is_urgent)
        self.submit_urgent_event()

    def get_urgent_event_type(self, index: int = 0) -> str:
        return self._text(self._urgent_event_item(index).get_by_test_id("urgent-event-type"))

    def get_urgent_event_time(self, index: int = 0) -> str:
        return self._text(self._urgent_event_item(index).get_by_test_id("urgent-event-time"))

    def get_urgent_event_description(self, index: int = 0) -> str:
        return self._text(self._urgent_event_item(index).get_by_test_id("urgent-event-description"))

    def is_urgent_event_marked_urgent(self, index: int = 0) -> bool:
        return self._urgent_event_item(index).get_attribute("data-urgent") == "true"

    def get_urgent_event_background_color(self, index: int = 0) -> str:
        return self._urgent_event_item(index).evaluate("el => getComputedStyle(el).backgroundColor")

    def get_urgent_event_border_left_color(self, index: int = 0) -> str:
        return self._urgent_event_item(index).evaluate("el => getComputedStyle(el).borderLeftColor")

    def is_urgent_event_highlighted_red(self, index: int = 0) -> bool:
        classes = self._urgent_event_item(index).get_attribute("class") or ""
        return "urgent-event-red" in classes

    def delete_urgent_event(self, index: int = 0) -> None:
        self.logger.info(f"Deleting urgent event at index {index}")
        self._urgent_event_item(index).get_by_test_id("delete-urgent-event-btn").click()

    # --- Events History ---

    def toggle_events_section(self) -> None:
        self.logger.info("Toggling events section")
        self.view_events_button.click()

    def open_events_section(self) -> None:
        """Open events history if not already visible."""
        if self.events_section.count() == 0 or not self.events_section.is_visible():
            self.logger.info("Opening events section")
            self.toggle_events_section()
        self.events_section.wait_for(state="visible")

    def get_event_row_count(self) -> int:
        return self.event_rows.count()

    def get_event_row_text(self, index: int = 0) -> str:
        return self._text(self._event_row(index))

    # --- Assertions ---

    def should_be_visible(self) -> None:
        self.page_container.wait_for(state="visible")
        assert self._text(self.dashboard_title) == "Task Board"

    def should_show_username(self, username: str) -> None:
        assert username in self._text(self.user_display)

    def should_have_no_tasks(self) -> None:
        self.no_tasks_message.wait_for(state="visible")
        assert self.no_tasks_message.is_visible()

    def should_have_tasks(self, count: int) -> None:
        self.wait_for_count(self.task_items, count)

    def should_have_urgent_events(self, count: int) -> None:
        self.wait_for_count(self.urgent_event_items, count)
