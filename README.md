# Kela UI Automation

Automated test framework for the Kela Task Board application using **Playwright** and **Pytest**.

> Base application provided by assignment: [github.com/hiladre/kela](https://github.com/hiladre/kela)  
> This repository contains the full automation solution for the Kela Task Board application, it includes both the test automation infrastructure and the app code itself.

---

## Table of Contents

- [Framework & Design Choices](#framework--design-choices)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Running the Tests](#running-the-tests)
- [Viewing Reports](#viewing-reports)
- [Test Coverage](#test-coverage)
- [Bugs & QA Findings](#bugs--qa-findings)
- [Assumptions](#assumptions)
- [Flaky Behavior & Mitigations](#flaky-behavior--mitigations)

---

## Framework & Design Choices

The framework is built on Playwright's Python sync API, `pytest`, and `pytest-playwright`.

The main design goal was maximum clarity. This assignment is small enough that a straightforward, readable framework is more valuable than introducing extra abstraction or tooling for its own sake.

At implementation level, that means the framework deliberately keeps three layers only:

- `tests/pages/base_page.py` for cross-page mechanics
- `tests/pages/login_page.py` and `tests/pages/dashboard_page.py` for page-specific flows
- `tests/test_*.py` modules for scenario assertions

### Architecture

```
BasePage  ->  LoginPage / DashboardPage  ->  test modules
```

- `BasePage` contains only shared mechanics: navigation, `data-testid` lookup, localStorage helpers, and a count-based wait helper.
- `LoginPage` and `DashboardPage` model page-specific behavior without wrapping every Playwright action behind a custom abstraction.
- Test modules stay focused on business scenarios and assertions rather than selectors.

In practice, the Page Object Model is used to expose business actions such as `login()`, `add_task()`, `delete_task()`, `add_urgent_event()`, and `open_events_section()` rather than low-level click/fill wrappers for every element. That keeps the tests readable while still making failures traceable back to the UI.

This keeps the framework maintainable. The page objects remove duplication, but the suite still reads like Playwright rather than a second test framework layered on top of it.

### Why Playwright + Pytest

- `pytest-playwright` provides the right lifecycle primitives out of the box: `browser`, `context`, and `page`.
- Each test gets a fresh `BrowserContext`, which isolates cookies and localStorage cleanly.
- Playwright locators and auto-waiting reduce the need for brittle synchronization logic.
- Pytest keeps parametrization, markers, fixtures, and reporting straightforward.
- The sync Playwright API was chosen intentionally: for this scope, linear test code is easier to read and review than introducing async ceremony without a practical payoff.
- Reporting stays with `pytest-html` and Playwright artifacts instead of adding Allure, because the built-in output already gives enough evidence for this project while keeping setup and documentation lighter.

This combination also maps well to the way the suite is written today:

- `pytest.mark.parametrize` is used for repeated validation paths instead of duplicated tests.
- `pytest-playwright` supplies the browser/context/page lifecycle and isolates state per test.
- `pytest.ini` centralizes execution defaults, report generation, screenshots, and traces.
- `pytest_collection_modifyitems()` in `conftest.py` enforces a logical execution order for review and debugging.

### Reliability Choices

- Synchronization is state-based where possible: visibility, counts, and URL waits instead of fixed sleeps.
- Browser settings such as viewport and `slow_mo` are centralized in `conftest.py`.
- Environment values such as base URL, credentials, and timeouts come from `tests/.env` through `tests/config/settings.py`.
- Failure diagnostics come from pytest-playwright and pytest-html rather than custom reporting hooks.
- DOM targeting is standardized through `data-testid`, which reduces selector drift from purely presentational changes.
- The framework uses explicit URL waits around login/logout because the app calls `window.location.reload()` in those flows.
- Count-based assertions such as `wait_for_count()` are used for sections that are conditionally removed from the DOM, not just hidden.

### Test Design

- Parametrization is used intentionally where the same behavior is validated across multiple inputs. In particular, the login suite uses parametrized cases for missing and blank credentials, and the urgent-events suite uses parametrized coverage for all supported event types.
- Module-level markers (`login`, `tasks`, `urgent_events`, `events_history`) make focused runs simple.
- The `authenticated_dashboard` fixture bypasses the UI login flow by injecting the `authUser` localStorage key directly via `add_init_script`, then navigating straight to `/dashboard`. This avoids repeating the login UI in every dashboard test (login coverage already lives in `test_login.py`) and eliminates the `window.location.reload()` race that the app triggers on form submission. For apps with real backend sessions, Playwright's `storage_state` would be the right tool — here, a single localStorage key is all the app checks.
- Randomized task data is used where uniqueness matters to avoid accidental collisions.
- Test execution is ordered logically: login first, then task flows, then urgent events, and finally events history.
---

## Project Structure

```
├── .gitignore
├── BUGS.md
├── README.md
├── pytest.ini
├── requirements.txt
├── tests/
│   ├── .env.example
│   ├── __init__.py
│   ├── conftest.py        # Pytest fixtures and pytest-playwright overrides
│   ├── config/            # Environment and framework settings
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── pages/             # Page objects
│   │   ├── __init__.py
│   │   ├── base_page.py
│   │   ├── dashboard_page.py
│   │   └── login_page.py
│   ├── test_login.py
│   ├── test_dashboard_tasks.py
│   ├── test_urgent_events.py
│   ├── test_events_history.py
│   └── utils/             # Shared helpers and constants
│       ├── __init__.py
│       └── helpers.py
└── tests/reports/         # HTML report and Playwright artifacts
```

The `__init__.py` files are kept intentionally. They define the Python package layout under `tests/` and support clean imports such as `from tests.pages.login_page import LoginPage`.

---

## Prerequisites

- **Node.js** (v18+) and **npm** – to run the React app
- **Python** (3.10+) – to run the test framework
- **Git**

---

## Installation

### Step 1 – Clone the repository

```bash
git clone https://github.com/Raz18/kela-automation-ui.git
cd kela-automation-ui
```

### Step 2 – Install app dependencies

```bash
npm install
```

### Step 3 – Create a Python virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 4 – Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 5 – Install Playwright browsers

```bash
playwright install chromium
```

### Step 6 – Configure environment

```bash
# macOS/Linux
cp tests/.env.example tests/.env

# Windows PowerShell
Copy-Item tests/.env.example tests/.env
```

The defaults in `.env.example` work out of the box for local runs (`BASE_URL=http://localhost:5173`).

---

## Running the Application

Start the React dev server (keep this terminal open):

```bash
npm run dev
```

The app will be available at **http://localhost:5173**.

---

## Running the Tests

Open a **second terminal** with the virtual environment activated.

All browser lifecycle, screenshot, and tracing options are provided by **pytest-playwright** via CLI flags.

### Headless (default)

```bash
python -m pytest tests/
```

### Headed (visible browser)

```bash
python -m pytest tests/ --headed
```

### Slow motion (for demos/debugging)

```bash
python -m pytest tests/ --headed --slowmo 500
```

### Choose browser engine

```bash
python -m pytest tests/ --browser chromium    # default
python -m pytest tests/ --browser firefox
python -m pytest tests/ --browser webkit
```

### Run a specific test suite

```bash
python -m pytest -m login            # Login tests only
python -m pytest -m tasks            # Task management tests only
python -m pytest -m urgent_events    # Urgent events tests only
python -m pytest -m events_history   # Events history tests only
```

### Run by keyword

```bash
python -m pytest -k "delete"         # All tests with "delete" in the name
```

### Run a concrete implemented scenario

```bash
python -m pytest tests/test_login.py -k "missing_or_blank_fields_show_error" -v
python -m pytest tests/test_dashboard_tasks.py -k "newest_first" -v -s
python -m pytest tests/test_urgent_events.py -k "marked_urgent_has_visual_indicator" --headed -v
```

These targeted runs are useful when debugging one business rule without paying the cost of the entire suite.

---

## Viewing Reports

After a test run, open the HTML report:

```
tests/reports/report.html
```

On failure, additional diagnostics are saved automatically (configured via `--screenshot only-on-failure` and `--tracing retain-on-failure` in `pytest.ini`):

| Artifact | Location |
|---|---|
| Screenshots | `tests/reports/artifacts/` |
| Playwright traces | `tests/reports/artifacts/` |

To view a trace file:

```bash
playwright show-trace tests/reports/artifacts/<trace-file>.zip
```

---

## Test Coverage

The suite contains **~66 test cases** (including parametrized expansions) across **4 modules** and covers the four functional areas from the assignment. The goal was broad functional coverage with a maintainable suite, not inflated test counts. Where current application behavior is known to be incorrect, a few tests intentionally characterize that behavior so the defect is reproducible and reviewable.

### `test_login.py` — 19 tests

| Class | Tests | What is verified |
|---|---|---|
| `TestLoginPageUI` | 2 | Login page renders correctly; username, password, and submit elements are present; password field is masked (`type="password"`). |
| `TestLoginValidation` | 8 | **Parametrized** — 5 combinations of empty/whitespace username and password produce a validation error; 2 short passwords (`"abc"`, `"123"`) trigger a length error; boundary check that a 4-character password succeeds. |
| `TestLoginSuccess` | 5 | Successful login redirects to dashboard; logged-in username is displayed; special-character usernames work; `authUser` stored in localStorage; previous error clears after a successful retry. |
| `TestLoginNavigation` | 4 | Unauthenticated user is redirected from `/dashboard`; unknown routes redirect to login; logout returns to login; logout clears `authUser` from localStorage. |

**Testing techniques used:** `pytest.mark.parametrize` for credential matrix, `localStorage` assertions via Playwright `evaluate()`, URL waits for full-page reloads caused by the app's `window.location.reload()`.

### `test_dashboard_tasks.py` — 19 tests

| Class | Tests | What is verified |
|---|---|---|
| `TestAddTaskDialog` | 4 | Dialog opens with correct title; closes on cancel; fields are empty on first open; fields reset after adding a task and reopening. |
| `TestAddTask` | 6 | Create task with all fields (name, time, description); create task with name only (defaults shown); submit without name blocked by HTML validation; newest task appears first; special-character names (including `<script>` tags); very long task names (200 chars). |
| `TestDeleteTask` | 3 | Delete a single task; delete the first of two tasks (remaining task checked); delete the last task shows "No tasks" empty state. |
| `TestTaskListUI` | 3 | Empty state message visible on fresh dashboard; task persists after `page.reload()`; tasks and history persist across logout → login cycle (same browser context). |
| `TestTaskEdgeCases` | 3 | Whitespace-only task name does not submit; rapid add/delete cycles (3×); delete all tasks one-by-one with count assertions after each step. |

**Testing techniques used:** `random_task_name()` helper for unique test data, `authenticated_dashboard` fixture for pre-login, count-based waits via `wait_for_count()`, HTML `validationMessage` check via `evaluate()`.

### `test_urgent_events.py` — 19 tests

| Class | Tests | What is verified |
|---|---|---|
| `TestUrgentEventDialog` | 6 | Dialog opens/closes (cancel button and overlay click); fields reset on reopen; urgent checkbox toggles on/off; submit without event type does not add. |
| `TestAddUrgentEvent` | 10 | **Parametrized** — each of the 4 event types (`attack`, `assault`, `breach`, `red`) adds correctly with its label; full-field creation with urgent flag; type-only creation shows defaults; urgent events show red styling (`background-color`, `border-left-color`); non-urgent events have neutral styling; newest event appears first across 3 events. |
| `TestDeleteUrgentEvent` | 2 | Delete a single event; delete one of two events (remaining event verified). |
| `TestUrgentEventPersistence` | 1 | Urgent event and its urgent flag survive `page.reload()`. |

**Testing techniques used:** `pytest.mark.parametrize` over `URGENT_EVENT_TYPES` list, computed CSS property assertions (`background-color`, `border-left-color`) for visual styling verification, DOM count waits for the section that is removed from DOM when empty.

### `test_events_history.py` — 9 tests

| Class | Tests | What is verified |
|---|---|---|
| `TestEventsToggle` | 3 | Events section hidden by default (DOM count = 0); toggle shows then hides the section; section title reads "Add History" (characterizes [BUG-002](BUGS.md)). |
| `TestEventsContent` | 6 | Empty state shows "No tasks added yet." message; adding a task creates a history row with correct text; 3 tasks produce 3 rows in newest-first order; adding an urgent event does **not** create a history row; deleting a task does **not** remove its history row; history persists after `page.reload()`. |

**Testing techniques used:** DOM-removal detection (section element count goes to 0 instead of `display: none`), text content assertions on history rows with `f'Task "{name}" added at'` pattern matching.

### Cross-cutting coverage

| Concern | How it is tested |
|---|---|
| **State isolation** | Each test gets a fresh `BrowserContext` via pytest-playwright, clearing cookies and localStorage. |
| **Persistence** | Reload tests in tasks, urgent events, and history modules verify localStorage-backed data survives navigation. |
| **Ordering** | Tasks, urgent events, and history rows are all verified to display newest-first. |
| **Edge cases** | Special characters, XSS-like payloads, whitespace-only inputs, long strings, and rapid add/delete cycles. |
| **Bug characterization** | 5 tests explicitly document current buggy behavior (linked to BUGS.md) so defects are reproducible during review. |

### Coverage Notes

- No exact duplicate tests were intentionally kept in the suite. There is some overlap between happy-path, edge-case, and persistence coverage, but each test exercises a distinct user flow or state.
- A small number of tests intentionally characterize the app's current buggy behavior so it is documented and reproducible during review. These are not target-state assertions and should be updated if the application is fixed:
- `test_tasks_persist_across_logout_login` reflects [BUG-006](BUGS.md) and shows that tasks/history leak across logout/login.
- `test_events_section_title` reflects [BUG-002](BUGS.md) and captures the current misleading "Add History" label.
- `test_event_row_not_created_for_urgent_events` reflects part of [BUG-010](BUGS.md) and shows that urgent events are missing from history.
- `test_add_task_with_very_long_name` reflects [BUG-008](BUGS.md) and shows that oversized task names are accepted.
- `test_password_exactly_4_chars_succeeds` reflects [BUG-004](BUGS.md) and shows that the current password rule is only a minimum length of 4.

---

## Bugs & QA Findings

All bugs are documented in [BUGS.md](BUGS.md), including severity, reproduction steps, expected vs actual behavior, and impact where relevant.

The most important findings are weak authentication, dashboard access bypass via localStorage, session data leakage across logout/login, and incomplete or misleading event-history behavior.

`BUGS.md` is the source of truth for the bug list to avoid duplicating the same content in two places.

---

## Assumptions

- The application is a client-side SPA with no backend. All data is stored in `localStorage`.
- "Authentication" is cosmetic — any non-empty username with a password of 4+ characters grants access. Tests are written around this behavior.
- Each test gets a fresh `BrowserContext` with cleared `localStorage`, so tests do not leak state to each other.
- The Events History section only tracks task creation events (not urgent event creation or deletions) — this appears intentional based on the app code.

---

## Flaky Behavior & Mitigations

| Behavior | Mitigation |
|---|---|
| App calls `window.location.reload()` during login and logout, which can race with Playwright navigation. | Tests explicitly wait for the resulting URL instead of assuming SPA-only navigation. |
| The urgent events section is removed from the DOM entirely when empty. | Page-object methods check element count before asserting visibility. |
| Overlay clicks can hit the modal body instead of the backdrop. | Overlay dismissal uses an explicit click position outside the dialog content. |
