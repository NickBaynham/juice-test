# Traceability Matrix: Login Validation

Each row links a scenario in `specs/bdd/markdown/login_validation.md` and `specs/bdd/features/login_validation.feature` back to the exploration session that produced the observation, and forward to its automation priority and status.

| Case ID | Feature | Scenario | Source Type | Source Reference | Observed Evidence | Expected Outcome | Automation Priority | Status | Notes |
|---|---|---|---|---|---|---|---|---|---|
| LV-204 | Login Validation | Login page initial state is empty and not submittable | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Step 2 | `#email.value === ""`; `#password.value.length === 0`; `#loginButton.disabled === true`; zero `<mat-error>` rendered. | Fields empty, Login disabled, no error messages visible | High | Ready | Smoke test of the form's default state |
| LV-203 | Login Validation | Required-field error appears after blurring an empty field | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Steps 3–4 | Empty Email blur → `<mat-error>` "Please provide an email address."; subsequent empty Password blur → additional `<mat-error>` "Please provide a password." | Per-field required error rendered after blur | High | Ready | Scenario Outline covers both fields |
| LV-201 | Login Validation | Email field accepts any non-empty value as syntactically valid | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Steps 5–7 | `#email.value ∈ {"@", "notanemail", "tester@example.com"}` each produced `ng-touched ng-dirty ng-valid` and no email-related `<mat-error>` | Form treats any non-empty Email value as valid (lock current behavior) | High | Needs Clarification | Pins anomaly L-01; blocked on Open Question Q1 |
| LV-202 | Login Validation | Password field accepts a single-character value as syntactically valid | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Step 8 | `#password.value === "a"` produced `ng-touched ng-dirty ng-valid`; `#loginButton.disabled === false` | Form treats any non-empty Password value as valid; Login enables (lock current behavior) | High | Needs Clarification | Pins anomaly L-02; blocked on Open Question Q2 |
| LV-208 | Login Validation | Failed login displays a generic, user-enumeration-safe error | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Step 9 | After clicking Login with `tester@example.com` / `a`, `<mat-error>` set contained exactly "Invalid email or password." | Generic error message that does not single out which field was wrong | High | Ready | Anti-user-enumeration regression guard |
| LV-209 | Login Validation | Failed login keeps the user on the login page | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Step 9 | After 401 response, URL stayed at `#/login`; `#loginButton.disabled === false` | URL unchanged; button enabled for retry | High | Ready | Locks the negative-path navigation contract |
| LV-210 | Login Validation | Failed login posts to the auth endpoint exactly once and receives 401 | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Step 10 | `browser_network_requests` filtered to `/rest/user/login` returned one entry: `POST → 401 Unauthorized` | Single POST to `/rest/user/login` returning 401 | High | Ready | Pins endpoint and response code |
| LV-211 | Login Validation | Password visibility toggle flips input type and accessible label | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Steps 11–12 | Click 1: `#password.type` `password→text`, `aria-label` `display→hide`. Click 2: reverse. `#password.value` unchanged. | Visibility toggle flips type and aria-label, preserves value | High | Ready | Locks both the visibility behavior and its a11y label |
| LV-212 | Login Validation | Remember-me checkbox toggles on click | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Steps 13–14 | Initial `.checked === false`; after label click `.checked === true` | Checkbox toggles on label click | Medium | Ready | Pure UI toggle; deeper persistence is out of scope |
| LV-213 | Login Validation | Login page exposes a Forgot-password link | MCP Session | sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md#login-page | "Forgot your password?" link `/url: "#/forgot-password"` | Link `href` points to `#/forgot-password` | Medium | Ready | Static link-contract check |
| LV-214 | Login Validation | Login page exposes a Register link | MCP Session | sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md#login-page | "Not yet a customer?" link `/url: "#/register"` | Link `href` points to `#/register` | Medium | Ready | Static link-contract check |
| LV-205 | Login Validation | Invalid login fields do not expose aria-invalid to assistive tech | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Steps 3–4 | Both `#email` and `#password` empty-blur → `ng-invalid` class present but `getAttribute("aria-invalid") === null` | Field is in an invalid state but `aria-invalid` is not set | Medium | Potential Defect | Pins PD-1; blocked on Q3 |
| LV-206 | Login Validation | Email field is rendered as a generic text input | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Step 2 | `#email.type === "text"` | Email input rendered as `type="text"`, not `type="email"` | Medium | Potential Defect | Pins PD-2; blocked on Q1 (linked to format-validation decision) |
| LV-207 | Login Validation | Failed login produces an unhandled 401 console line | MCP Session | sessions/mcp-exploration/juice-shop/login-validation_session.md#action-timeline Step 9 + browser_console_messages | One console error matching `/Failed to load resource.*401/` after Login click | Console line present today; desired state pending Q6 | Do Not Automate | Needs Clarification | Defect investigation; await Q6 before automating |

## Status Legend

- **Draft** — Spec is in progress and not ready for review.
- **Ready** — Spec is reviewed and ready for execution or automation work.
- **Needs Review** — Spec needs another reviewer pass.
- **Needs Clarification** — Open questions block readiness.
- **Potential Defect** — Observed behavior may not match intended behavior.
- **Automated** — Scenario is covered by an automated test.
- **Do Not Automate** — Scenario should remain manual or exploratory.

## Cross-References

- Session report: [login-validation_session.md](../../../sessions/mcp-exploration/juice-shop/login-validation_session.md)
- Markdown spec: [login_validation.md](../markdown/login_validation.md)
- Gherkin feature: [login_validation.feature](../features/login_validation.feature)
- Automation candidate review: [login_validation_automation_candidates.md](../automation/login_validation_automation_candidates.md)
- BDD quality review: [login_validation_bdd_quality_review.md](../reviews/login_validation_bdd_quality_review.md)
