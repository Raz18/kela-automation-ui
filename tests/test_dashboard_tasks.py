"""tests/test_dashboard_tasks.py – Task management test suite."""

from __future__ import annotations

import pytest

from tests.config import settings
from tests.pages.dashboard_page import DashboardPage
from tests.utils.helpers import random_task_name


pytestmark = pytest.mark.tasks


class TestAddTaskDialog:

    def test_add_task_dialog_opens(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_task_dialog()
        assert authenticated_dashboard.add_task_dialog.is_visible()
        assert authenticated_dashboard.dialog_title.text_content() == "Add New Task"

    def test_add_task_dialog_closes_on_cancel(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_task_dialog()
        authenticated_dashboard.close_add_task_dialog()
        authenticated_dashboard.add_task_dialog.wait_for(state="hidden")
        assert not authenticated_dashboard.add_task_dialog.is_visible()

    def test_add_task_dialog_fields_are_empty_on_open(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_task_dialog()
        assert authenticated_dashboard.task_name_input.input_value() == ""
        assert authenticated_dashboard.task_time_input.input_value() == ""
        assert authenticated_dashboard.task_description_input.input_value() == ""

    def test_add_task_dialog_fields_cleared_on_reopen(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_task("Some task", "10:00 AM", "Desc")
        authenticated_dashboard.open_add_task_dialog()
        assert authenticated_dashboard.task_name_input.input_value() == ""
        assert authenticated_dashboard.task_time_input.input_value() == ""
        assert authenticated_dashboard.task_description_input.input_value() == ""


class TestAddTask:

    def test_add_task_with_all_fields(self, authenticated_dashboard: DashboardPage):
        name = random_task_name()
        authenticated_dashboard.add_task(name, "3:00 PM", "Important deliverable")
        authenticated_dashboard.should_have_tasks(1)
        assert authenticated_dashboard.get_task_name(0) == name
        assert authenticated_dashboard.get_task_time(0) == "3:00 PM"
        assert authenticated_dashboard.get_task_description(0) == "Important deliverable"

    def test_add_task_with_name_only(self, authenticated_dashboard: DashboardPage):
        name = random_task_name()
        authenticated_dashboard.add_task(name)
        authenticated_dashboard.should_have_tasks(1)
        assert authenticated_dashboard.get_task_name(0) == name
        assert authenticated_dashboard.get_task_time(0) == "Not specified"
        assert authenticated_dashboard.get_task_description(0) == "No description"

    def test_add_task_without_name_does_not_submit(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.open_add_task_dialog()
        authenticated_dashboard.task_time_input.fill("10:00")
        authenticated_dashboard.task_description_input.fill("desc")
        authenticated_dashboard.submit_task()
        # check the native validation message if supported by the browser
        msg = authenticated_dashboard.task_name_input.evaluate("el => el.validationMessage")
        assert "fill out this field" in msg.lower()
        # Dialog should still be open (HTML validation prevents submit)
        assert authenticated_dashboard.add_task_dialog.is_visible()
        authenticated_dashboard.close_add_task_dialog()
        authenticated_dashboard.should_have_no_tasks()
       
        

    def test_add_multiple_tasks_shows_newest_first(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_task("First task")
        authenticated_dashboard.add_task("Second task")
        authenticated_dashboard.add_task("Third task")
        authenticated_dashboard.should_have_tasks(3)
        assert authenticated_dashboard.get_task_name(0) == "Third task"
        assert authenticated_dashboard.get_task_name(1) == "Second task"
        assert authenticated_dashboard.get_task_name(2) == "First task"

    def test_add_task_with_special_characters(self, authenticated_dashboard: DashboardPage):
        name = "Task <script>alert('x')</script>"
        authenticated_dashboard.add_task(name)
        authenticated_dashboard.should_have_tasks(1)
        assert authenticated_dashboard.get_task_name(0) == name

    def test_add_task_with_very_long_name(self, authenticated_dashboard: DashboardPage):
        name = "A" * 200
        authenticated_dashboard.add_task(name)
        authenticated_dashboard.should_have_tasks(1)
        assert authenticated_dashboard.get_task_name(0) == name


class TestDeleteTask:

    def test_delete_single_task(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_task("Deletable task")
        authenticated_dashboard.should_have_tasks(1)
        authenticated_dashboard.delete_task(0)
        authenticated_dashboard.should_have_no_tasks()

    def test_delete_first_of_multiple_tasks(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_task("Task A")
        authenticated_dashboard.add_task("Task B")
        authenticated_dashboard.should_have_tasks(2)
        authenticated_dashboard.delete_task(0)
        authenticated_dashboard.should_have_tasks(1)
        assert authenticated_dashboard.get_task_name(0) == "Task A"

    def test_delete_last_task_shows_empty_message(self, authenticated_dashboard: DashboardPage):
        authenticated_dashboard.add_task("Only task")
        authenticated_dashboard.delete_task(0)
        authenticated_dashboard.should_have_no_tasks()
        assert authenticated_dashboard.no_tasks_message.is_visible()


class TestTaskListUI:

    def test_empty_state_message(self, authenticated_dashboard: DashboardPage):
        assert authenticated_dashboard.no_tasks_message.is_visible()
        assert "No tasks" in authenticated_dashboard.no_tasks_message.text_content()

    def test_task_persists_after_page_reload(self, authenticated_dashboard: DashboardPage):
        name = random_task_name()
        authenticated_dashboard.add_task(name, "1:00 PM", "Persist test")
        authenticated_dashboard.reload()
        authenticated_dashboard.should_have_tasks(1)
        assert authenticated_dashboard.get_task_name(0) == name

    def test_tasks_persist_across_logout_login(
        self, authenticated_dashboard: DashboardPage, login_page, dashboard_page
    ):
        name = random_task_name()
        authenticated_dashboard.add_task(name)
        authenticated_dashboard.logout()
        login_page.page.wait_for_url("**/", timeout=settings.NAVIGATION_TIMEOUT)
        login_page.login_as_default_user()
        dashboard_page.should_be_visible()
        dashboard_page.should_have_tasks(1)
        assert dashboard_page.get_task_name(0) == name
        dashboard_page.open_events_section()
        assert dashboard_page.get_event_row_count() == 1
        assert f'Task "{name}" added at' in dashboard_page.get_event_row_text(0)


class TestTaskEdgeCases:

    def test_add_task_with_only_whitespace_name(self, authenticated_dashboard: DashboardPage):
        """HTML required attribute should prevent submission with whitespace-only name."""
        authenticated_dashboard.open_add_task_dialog()
        authenticated_dashboard.task_name_input.fill("   ")
        authenticated_dashboard.submit_task()
        # The form should still be open or the task name should be trimmed
        # Depending on app behavior, verify no empty-named task is added
        authenticated_dashboard.close_add_task_dialog()
        authenticated_dashboard.should_have_no_tasks()

    def test_rapid_add_delete_cycle(self, authenticated_dashboard: DashboardPage):
        """Add and immediately delete several tasks in sequence."""
        for i in range(3):
            authenticated_dashboard.add_task(f"Rapid-{i}")
            authenticated_dashboard.delete_task(0)
        authenticated_dashboard.should_have_no_tasks()

    def test_delete_all_tasks_one_by_one(self, authenticated_dashboard: DashboardPage):
        for i in range(3):
            authenticated_dashboard.add_task(f"Bulk-{i}")

        authenticated_dashboard.should_have_tasks(3)
        for remaining in (2, 1, 0):
            authenticated_dashboard.delete_task(0)
            if remaining:
                authenticated_dashboard.should_have_tasks(remaining)
            else:
                authenticated_dashboard.should_have_no_tasks()