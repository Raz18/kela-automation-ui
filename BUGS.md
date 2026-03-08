# Bugs & QA Findings

This document lists all bugs and quality issues discovered during manual exploration and automated testing of the Kela Task Board application.

---

## BUG-001: No Real Authentication – Any Username Accepted

| Field       | Details |
|-------------|---------|
| **Severity** | Critical |
| **Component** | Login |
| **Steps** | 1. Enter any arbitrary username (e.g. `fakeuser123`). 2. Enter any password ≥ 4 characters. 3. Click Login. |
| **Expected** | Login should validate against a real user database or at least a predefined set of credentials. |
| **Actual** | Login succeeds with *any* username and *any* password of 4+ characters. There is no server-side or client-side credential verification. |
| **Impact** | Authentication is effectively non-existent; anyone can access the dashboard. |

---

## BUG-002: Events Section Title Says "Add History" Instead of Describing Content

| Field       | Details |
|-------------|---------|
| **Severity** | Low (UI/UX) |
| **Component** | Dashboard → Events History |
| **Steps** | 1. Login and navigate to the Dashboard. 2. Click "View Events". |
| **Expected** | The section title should clearly describe the content, e.g. "Task History" or "Event Log". |
| **Actual** | The title reads **"Add History"**, which is vague and misleading. A user may confuse this with an action rather than a display section. |

---

## BUG-003: `window.location.reload()` Called After Navigation (Login & Logout)

| Field       | Details |
|-------------|---------|
| **Severity** | Medium |
| **Component** | Login / Logout |
| **Steps** | 1. Login successfully, or 2. Click Logout on the Dashboard. |
| **Expected** | React Router's `navigate()` should be sufficient to change routes without a full page reload. |
| **Actual** | `window.location.reload()` is called immediately after `navigate()`. This causes: (a) a full page reload (losing any in-memory state), (b) a brief flash/flicker during transition, (c) potential flaky behaviour in automated tests due to the page reloading while Playwright is still interacting. |
| **Impact** | Poor UX due to flash, and it makes tests brittle — requiring extra waits. |

---

## BUG-004: No Password Complexity Requirements

| Field       | Details |
|-------------|---------|
| **Severity** | Medium |
| **Component** | Login |
| **Steps** | 1. Enter any username. 2. Enter "1234" as the password. 3. Click Login. |
| **Expected** | Password should have minimum complexity rules (e.g. letters + numbers, or a minimum length greater than 4). |
| **Actual** | Any 4-character string is accepted (e.g. "aaaa", "1234", "    " after trimming is checked separately). |

---

## BUG-005: No Confirmation Before Deleting Tasks or Urgent Events

| Field       | Details |
|-------------|---------|
| **Severity** | Medium (UX) |
| **Component** | Dashboard → Tasks / Urgent Events |
| **Steps** | 1. Add a task or urgent event. 2. Click "Delete". |
| **Expected** | A confirmation dialog (e.g. "Are you sure?") should appear before deleting. |
| **Actual** | The item is deleted immediately with no confirmation. Accidental clicks lead to permanent data loss. |

---

## BUG-006: Logging in as different user Does Not Clear Tasks / Urgent Events / Event History

| Field       | Details |
|-------------|---------|
| **Severity** | Medium |
| **Component** | Dashboard → Logout |
| **Steps** | 1. Login as "userA". 2. Add tasks and urgent events. 3. Logout. 4. Login as "userB". |
| **Expected** | Each user's data should be isolated. "userB" should not see "userA"'s tasks. |
| **Actual** | `localStorage.removeItem('authUser')` only removes the auth key. Tasks, urgent events, and event history persist in `localStorage` and are visible to the next user who logs in. |
| **Impact** | Data leakage between different user sessions. |

---

## BUG-007: Dashboard Route Not Truly Protected

| Field       | Details |
|-------------|---------|
| **Severity** | Medium |
| **Component** | Routing |
| **Steps** | 1. Open the browser console. 2. Run `localStorage.setItem('authUser', 'hacker')`. 3. Navigate to `/dashboard`. |
| **Expected** | Access to the dashboard should require proper authentication tokens or session validation. |
| **Actual** | Simply setting `authUser` in localStorage is enough to bypass the "authentication" and access the full dashboard. |

---

## BUG-008: No Input Length Limit on Task Name / Description Fields

| Field       | Details |
|-------------|---------|
| **Severity** | Low |
| **Component** | Dashboard → Add Task / Add Urgent Event |
| **Steps** | 1. Open Add Task dialog. 2. Paste 10,000 characters into the Task Name field. 3. Submit. |
| **Expected** | Fields should have a `maxLength` attribute or client-side validation to prevent excessively long input. |
| **Actual** | Any amount of text is accepted, potentially causing layout overflow and localStorage quota issues. |

---

## BUG-009: Task Time Field Accepts Free-Form Text (No Validation)

| Field       | Details |
|-------------|---------|
| **Severity** | Low |
| **Component** | Dashboard → Add Task / Add Urgent Event |
| **Steps** | 1. Open Add Task. 2. In the "Task Time" field, type "not a time". 3. Submit. |
| **Expected** | Time field should either use an `<input type="time">` / date-time picker, or validate the format. |
| **Actual** | Any arbitrary text is accepted and displayed as-is (e.g. "banana" appears as the task time). |
---

## BUG-010: Events History Only Logs Task Creation – Missing Delete and Urgent Event Actions

| Field       | Details |
|-------------|---------|
| **Severity** | Medium |
| **Component** | Dashboard → Events History |
| **Steps** | 1. Login and add a task. 2. Delete the task. 3. Add an urgent event. 4. Click "View Events". |
| **Expected** | The events history should log all user actions — task additions, task deletions, urgent event additions, and urgent event deletions. |
| **Actual** | Only task creation entries appear. Deleting a task, adding an urgent event, or deleting an urgent event produces no history entry. The "View Events" button implies a complete activity log, but the feature is incomplete. |
| **Impact** | The button label is misleading and the history section gives users an inaccurate/incomplete picture of what happened on the board. |

---

## Assumptions & Notes

- The application is a client-side SPA with no backend. All data is stored in `localStorage`.
- "Authentication" is purely cosmetic — any non-empty username + a password of ≥ 4 characters grants access.
- The `window.location.reload()` after `navigate()` in both login and logout flows can cause test flakiness. In the automation framework, this is mitigated by using `page.wait_for_url()` and Playwright's auto-waiting locator methods.
- The Events section only tracks task creation events, not urgent event creation or deletion events — this appears intentional but could be confusing to users.
