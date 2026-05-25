# Automation Candidate Review: Login Validation

| Scenario ID | Scenario | Priority | Recommended Automation Type | Rationale | Risks | Notes |
|---|---|---|---|---|---|---|
| LV-204 | Login page initial state is empty and not submittable | High | Playwright UI | Pure DOM smoke test; cheap, stable, runs on every PR; guards the form's default contract. | None. | Smoke target. |
| LV-203 | Required-field error appears after blurring an empty field | High | Playwright UI | Scenario Outline over Email + Password; pins the required-validator contract. | Localization risk: error strings are English literals. If a locale switcher is introduced, parameterize by translation key. | Use programmatic blur via keyboard Tab to avoid scroll-based click flakiness. |
| LV-201 | Email field accepts any non-empty value as syntactically valid | High | Playwright UI | Lock-current-behavior regression target for anomaly L-01. Fires the day a real email validator is added. | Status is Needs Clarification — Q1 may resolve to "add real validation" which will invalidate this scenario. Coordinate with PO before merging the test. | Run in `@needs-clarification` lane so it can be selectively skipped while Q1 is pending. |
| LV-202 | Password field accepts a single-character value as syntactically valid | High | Playwright UI | Lock-current-behavior regression target for anomaly L-02. | Same as LV-201; Q2 may invalidate the scenario. | Do not log the password value, even though it is a literal `a` and not sensitive — keep the no-credentials-in-logs hygiene strict. |
| LV-208 | Failed login displays a generic, user-enumeration-safe error | High | Playwright UI | Anti-user-enumeration regression guard; an unintended message change would leak account-existence information. | Backend may eventually rate-limit; if rate-limit is hit during CI the test will see a different message. Provide a unique unregistered email per test run if needed. | Pair with LV-210 in the same suite so a network anomaly does not get attributed to the UI message. |
| LV-209 | Failed login keeps the user on the login page | High | Playwright UI | Locks the negative-path navigation contract. | None. | Assert on URL using `endsWith("#/login")` to avoid coupling to absolute base URL. |
| LV-210 | Failed login posts to the auth endpoint exactly once and receives 401 | High | API + UI (mixed) | Pins the auth endpoint and response code via network listener. Detects retry storms, method changes, or endpoint renames. | Requires a Playwright route or request listener around the click; counting requests is timing-sensitive. Wait for the response, then assert. | The "exactly once" claim is a regression guard against accidental auto-retry; pin it carefully. |
| LV-211 | Password visibility toggle flips input type and accessible label | High | Playwright UI | Locks both the visibility behavior and its accessible label, which screen readers rely on. | The visible password value is on screen during the visible state; tests must not snapshot or log the value. | Two clicks one assertion each: keep the test small and obvious. |
| LV-212 | Remember-me checkbox toggles on click | Medium | Playwright UI | Cheap UI toggle assertion. | Material's overlay swallows clicks targeted at the raw `<input>` — the test must click the label. | Deeper persistence requires authenticated flow; out of scope. |
| LV-213 | Login page exposes a Forgot-password link | Medium | Playwright UI | Static link-contract assertion; protects against link-rot regressions. | None. | One-line `href` check. |
| LV-214 | Login page exposes a Register link | Medium | Playwright UI | Static link-contract assertion paired with LV-213. | None. | One-line `href` check. |
| LV-205 | Invalid login fields do not expose aria-invalid to assistive tech | Medium | Playwright UI (a11y) | Locks the current accessibility gap (PD-1) as a regression target until product owner decides whether to wire `aria-invalid`. | Status is Needs Clarification — Q3 may flip the desired state. If `aria-invalid` is wired, invert the assertion. | Tag as `@a11y @needs-clarification` so it can run separately from green-path a11y suites. |
| LV-206 | Email field is rendered as a generic text input | Medium | Playwright UI | Locks PD-2 ("Email input is type=text"). Trivial assertion. | Linked to Q1 — if real email validation is added, this scenario will need to flip with LV-201. | One-line `type === "text"` check. |
| LV-207 | Failed login produces an unhandled 401 console line | Do Not Automate | Manual | Defect investigation pending Q6. Automating without a decided desired state would lock an outcome that is not yet wanted. | Console error counting is monitoring-relevant; automating prematurely creates a maintenance burden either way. | When Q6 resolves: if the desired state is "no console errors on auth failure", flip the assertion and promote to High Playwright UI. If "current behavior is fine", retire the scenario. |

## Priority Definitions

- **High** — Core smoke paths, business-critical transactions, stable workflows, high regression risk, security or money-related flows, scenarios that should run in CI.
- **Medium** — Useful regression coverage, moderate business value, flows that are mostly stable, scheduled or nightly test candidates.
- **Low** — Informational checks, exploratory observations, low-risk areas, UI areas likely to change, cases better suited for occasional review.
- **Do Not Automate** — Subjective visual inspection, unstable behavior, one-time exploratory observations, behavior without a clear expected result, unclear or disputed requirements.

## Recommended Automation Types

- Playwright UI
- API
- Unit
- Integration
- Manual
- Do Not Automate
- Needs Clarification

## Suite Assembly

If all scenarios pass Q1–Q6 review and ship, the recommended grouping is:

- **Smoke (CI on every PR):** LV-204, LV-203, LV-208, LV-209, LV-210, LV-211 (six fast scenarios; no real auth needed).
- **Regression (nightly):** LV-201, LV-202, LV-212, LV-213, LV-214, LV-206.
- **Accessibility (separate run, behind `@a11y` tag):** LV-205, LV-211 (the a11y aspect of LV-211 belongs in both suites; tag accordingly).
- **Manual / Investigation:** LV-207 — keep in the spec but excluded from automated runs until Q6 lands.
