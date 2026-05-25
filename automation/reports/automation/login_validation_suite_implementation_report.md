# Suite Implementation Report: Login Validation (Juice Shop)

## Summary

Converted the High-priority, `@automatable`, non-`@needs-clarification` subset of the `login_validation` BDD spec into Python Playwright/PyTest automation under `automation/tests/ui/juice_shop/`. Six scenarios from the spec map to six pytest test functions (one of which is parametrized into two test instances), for a total of **7/7 passing** against a live Juice Shop v20.0.0 instance at `http://127.0.0.1:3000`.

Feature: Login Validation
Source BDD spec: `specs/bdd/markdown/login_validation.md`
Source Gherkin: `specs/bdd/features/login_validation.feature`
Predecessor session: `sessions/mcp-exploration/juice-shop/login-validation_session.md`
Automation candidate review: `specs/bdd/automation/login_validation_automation_candidates.md`

## Scenarios Implemented

| Scenario ID | Pytest Test | Result |
|---|---|---|
| LV-204 | `test_lv_204_initial_state_is_empty_and_not_submittable` | PASSED |
| LV-203 (Outline, email) | `test_lv_203_required_field_error_appears_after_blur[email]` | PASSED |
| LV-203 (Outline, password) | `test_lv_203_required_field_error_appears_after_blur[password]` | PASSED |
| LV-208 | `test_lv_208_failed_login_shows_generic_error` | PASSED |
| LV-209 | `test_lv_209_failed_login_keeps_user_on_login_page` | PASSED |
| LV-210 | `test_lv_210_failed_login_posts_to_auth_endpoint_once_with_401` | PASSED |
| LV-211 | `test_lv_211_password_visibility_toggle_flips_input_type_and_label` | PASSED |

Run time: 6.11s for 7 tests (after framework fixes). Reports at `automation/reports/html/report.html` and `automation/reports/junit/results.xml`.

## Scenarios Skipped (with reason)

| Scenario ID | Reason |
|---|---|
| LV-201 | `@needs-clarification` (Q1 — is "no email format validation" intentional?). |
| LV-202 | `@needs-clarification` (Q2 — is "no password minimum length" intentional?). |
| LV-205 | Medium priority + `@needs-clarification` (Q3 — should `aria-invalid` be wired?). |
| LV-206 | Medium priority + `@needs-clarification` (Q1 cross-link). |
| LV-207 | `Do Not Automate` (defect investigation, pending Q6). |
| LV-212 | Medium priority. Per skill rules, only High + `@automatable` are converted in this pass. |
| LV-213 | Medium priority. |
| LV-214 | Medium priority. |

When the open questions land, the Medium / `@needs-clarification` scenarios can be added in a separate pass.

## Files Created or Modified

### Created

- `automation/framework/pages/juice_shop/__init__.py` — package marker for Juice Shop page objects.
- `automation/framework/pages/juice_shop/login_page.py` — `LoginPage` for Juice Shop. Exposes `email_input`, `password_input`, `login_button`, `password_visibility_toggle`, `mat_errors`, `server_error_banner`, `forgot_password_link`, `register_link`, plus action methods `fill_email`, `fill_password`, `blur_active_field`, `submit`, `toggle_password_visibility`.
- `automation/framework/models/login_credential.py` — `LoginCredential` frozen dataclass (email, password, `expected_to_authenticate`). Holds an email + password pair without forcing the SauceDemo-shaped `User` model.
- `automation/test_data/juice_shop_local/login.yaml` — test data for the unregistered credential, malformed email examples, expected required-field messages, and the generic auth-failure message.
- `automation/tests/ui/juice_shop/__init__.py` — package marker for Juice Shop tests.
- `automation/tests/ui/juice_shop/test_login_validation.py` — the seven implemented tests.

### Modified

- `automation/config/environments.yaml` — added a `juice_shop_local` environment pointing at `http://127.0.0.1:3000` with its own `test_data_path: test_data/juice_shop_local`.
- `automation/tests/conftest.py` — added Juice Shop fixtures: `juice_shop_settings` (session-scoped, loads `juice_shop_local` regardless of `APP_ENV`), `juice_shop_login_page` (seeds `welcomebanner_status=dismiss` and `cookieconsent_status=dismiss` cookies on the context before navigation), `juice_shop_login_data` (raw YAML map), `juice_shop_unregistered_credential` (`LoginCredential`).

The existing SauceDemo fixtures and page objects were not touched.

## Implementation Highlights

### Framework extension strategy

The framework was scaffolded for SauceDemo (`base_url: https://www.saucedemo.com`, SauceDemo-shaped `User` model, SauceDemo-shaped page objects). To add Juice Shop without disrupting SauceDemo:

1. A new environment `juice_shop_local` lives alongside `local`/`dev`/`qa` in `environments.yaml`. The Juice Shop fixtures load it explicitly via `load_settings("juice_shop_local")`, independent of `APP_ENV`. This decouples the two app suites and lets `make test` run them in the same invocation.
2. Juice Shop page objects live under a `framework/pages/juice_shop/` subfolder. Tests import `from framework.pages.juice_shop.login_page import LoginPage as JuiceShopLoginPage`. SauceDemo tests are unaffected.
3. Juice Shop test data lives under `test_data/juice_shop_local/`. Loaded ad-hoc in the fixture via PyYAML rather than extending the SauceDemo-shaped data loader, because Juice Shop login data does not fit the existing `User`/`Product`/`CheckoutCustomer` shapes.
4. The same `LoginCredential` dataclass works for any negative-path login test against any app; placed at `framework/models/login_credential.py` so future Juice Shop authenticated-flow work can reuse it.

### Locator choices

| Element | Locator | Justification |
|---|---|---|
| Email input | `#email` | Stable id in Juice Shop v20. Higher signal than `get_by_label("Email")` because the form has only one Email field. |
| Password input | `#password` | Stable id. |
| Login button | `#loginButton` | Stable id. |
| Password visibility toggle | `button[aria-label="Button to display the password"], button[aria-label="Button to hide the password"]` | Two-state button — the aria-label flips with state, and matching either lets a single locator hit both. |
| Required-field errors | `mat-error` filtered by text | Inline `<mat-error>` elements. Filter by literal message text from the spec. |
| Server rejection banner | `div.error` | NOT a `<mat-error>`. See "Correction to the predecessor session" below. |
| Forgot password / Register | `get_by_role("link", name=...)` | Accessible names match the visible link text. |

No XPath used. No `data-test` fallbacks. All locators map to a user-visible affordance.

### Correction to the predecessor session

The login-validation MCP session report (Action Timeline Step 9) recorded that the post-401 "Invalid email or password." message renders inside a `<mat-error>`. **That observation was wrong.** The actual element is `<div class="error">` nested inside `mdc-card`. The conflation happened because the MCP session's `document.querySelectorAll('mat-error, .mat-error')` returned multiple elements; the test code subsequently assumed a single rendering surface.

This implementation report supersedes that observation for the locator strategy. The session report itself can be left as-is (it is a record of what was queried, not a contract) or updated in a follow-up pass.

## Test Results

```
$ APP_ENV=local pdm run pytest tests/ui/juice_shop/test_login_validation.py -v
...
tests/ui/juice_shop/test_login_validation.py::test_lv_204_initial_state_is_empty_and_not_submittable[chromium] PASSED [ 14%]
tests/ui/juice_shop/test_login_validation.py::test_lv_203_required_field_error_appears_after_blur[chromium-email] PASSED [ 28%]
tests/ui/juice_shop/test_login_validation.py::test_lv_203_required_field_error_appears_after_blur[chromium-password] PASSED [ 42%]
tests/ui/juice_shop/test_login_validation.py::test_lv_208_failed_login_shows_generic_error[chromium] PASSED [ 57%]
tests/ui/juice_shop/test_login_validation.py::test_lv_209_failed_login_keeps_user_on_login_page[chromium] PASSED [ 71%]
tests/ui/juice_shop/test_login_validation.py::test_lv_210_failed_login_posts_to_auth_endpoint_once_with_401[chromium] PASSED [ 85%]
tests/ui/juice_shop/test_login_validation.py::test_lv_211_password_visibility_toggle_flips_input_type_and_label[chromium] PASSED [100%]

============================== 7 passed in 6.11s ===============================
```

## Iteration Log (what failed first and why)

Two correctable issues surfaced during the first runs against the live app.

### Issue 1 — Welcome and cookie banners blocked clicks (Framework Issue)

**Symptom:** LV-208, LV-209, LV-210 timed out trying to click `#loginButton` with the message `<a target="_blank" href="https://owasp-juice.shop">...</a> from <div class="cdk-overlay-container">…</div> subtree intercepts pointer events`.

**Root cause:** Juice Shop renders a "Welcome to OWASP Juice Shop!" modal and a cookie-consent banner on first visit. The pytest-playwright contexts are ephemeral and re-display these every test; the MCP exploration session had persisted dismissals across runs and never hit this.

**Wrong fix attempted first:** Seeding `welcomebanner_status` and `cookieconsent_status` into `localStorage` via `page.add_init_script`. No effect — Juice Shop reads these from **cookies**, not localStorage.

**Correct fix:** `page.context.add_cookies([{name: 'welcomebanner_status', value: 'dismiss', url: base_url}, {name: 'cookieconsent_status', value: 'dismiss', url: base_url}])` inside the `juice_shop_login_page` fixture before navigation. Scoped to Juice Shop fixtures so SauceDemo tests are unaffected.

**Classification:** Framework Issue (the framework's open-the-page step needed app-specific banner handling).

### Issue 2 — Wrong server-error locator (Locator Issue)

**Symptom:** After fixing Issue 1, LV-208 and LV-209 still failed with `Locator expected to be visible — waiting for locator("mat-error").first`.

**Root cause:** The predecessor session report claimed the post-401 message renders inside a `<mat-error>`. The actual DOM is `<div class="error">` inside the login `mdc-card`. The `<mat-error>` selector matches only the inline blur-required validators.

**Correct fix:** Added a `server_error_banner` locator on `LoginPage` for `div.error`; LV-208 and LV-209 updated to use it. `mat_errors` stays for the blur-required cases (LV-203).

**Classification:** Locator Issue (locator was wrong for the case being tested; the application behavior is fine).

## Open Questions and Potential Defects

All open questions and potential defects from the BDD spec remain unchanged. Specifically, none of the Q1–Q6 / PD-1–PD-3 items were resolved by this automation pass — converting `@needs-clarification` scenarios is deliberately deferred.

One additional observation from automation that did not appear in the BDD spec or session report:

- **PD-OBS-1 (locator fragility)** — The login form has two distinct error surfaces (`<mat-error>` for blur, `<div class="error">` for server rejection). Documenting both in the BDD spec or session report would make future automation against this form clearer and would have caught this implementation mistake in the BDD-review pass. Recommend the next BDD-review iteration adds an "Error rendering" section to the LoginPage page model in `specs/bdd/markdown/login_validation.md`.

## Adherence Checklist

- [x] Source spec is referenced in every new test docstring (BDD spec path + scenario name + Scenario ID).
- [x] Tests follow Arrange / Act / Assert with top-level `expect` assertions.
- [x] No `time.sleep` and no arbitrary `wait_for_timeout` introduced.
- [x] Page objects expose locators and actions; no business assertions are hidden inside them.
- [x] No components needed for this scope (no reusable UI regions repeat across pages yet).
- [x] Fixtures named for the resource; live in `automation/tests/conftest.py`.
- [x] No hard-coded URLs, credentials, or message strings in tests. All literals come from `test_data/juice_shop_local/login.yaml`.
- [x] Test data lives under `automation/test_data/juice_shop_local/`.
- [x] Locators follow the priority order (role/name and id); no XPath used.
- [x] Existing patterns reused (`BasePage`, the `page`/`settings` fixture wiring, the conftest hook for failure screenshots).
- [x] Implementation report written.
- [x] No Cucumber/Behave artifacts introduced.
- [x] No secrets committed (the only literal credential is a synthetic, intentionally-not-real `tester@example.com` / `a`).
- [x] No automatic commits, pushes, or pull requests performed.

## Recommended Next Steps

1. Add an "Error rendering" subsection to the LoginPage page-model section in `specs/bdd/markdown/login_validation.md` that documents both `<mat-error>` and `<div class="error">` surfaces so the next person doesn't re-make the locator mistake.
2. Resolve Q3 (the `aria-invalid` accessibility question) and add LV-205 to the automated suite in a follow-up pass.
3. Resolve Q1/Q2 and decide whether LV-201/LV-202 stay as "lock current behavior" automations or get retired.
4. When ready to convert the next feature spec, the Juice Shop subfolder structure and fixture pattern established here are the templates to follow:
   - `framework/pages/juice_shop/<feature>_page.py`
   - `test_data/juice_shop_local/<feature>.yaml`
   - `tests/ui/juice_shop/test_<feature>.py`
   - Fixtures in `tests/conftest.py` under the "Juice Shop fixtures" section.
