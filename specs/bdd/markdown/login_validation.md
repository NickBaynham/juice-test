# Feature: Login Validation

## Business Goal

Let an anonymous Juice Shop user submit credentials only when both fields are populated, give that user immediate, accessible feedback when a required field is empty, and surface a single, user-enumeration-safe error when the backend rejects the credentials. The goal is to keep the login surface usable and predictable, and to lock the observed v20.0.0 behavior so any future change (intentional or not) is noticed.

## Source Material

- Exploration session: `sessions/mcp-exploration/juice-shop/login-validation_session.md`
- Predecessor sessions: `sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md`, `sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md`
- Browser/MCP observations: `.playwright-mcp/page-2026-05-25T18-49-36-345Z.yml`, `.playwright-mcp/page-2026-05-25T18-51-15-389Z.yml`, `.playwright-mcp/page-2026-05-25T18-51-35-235Z.yml`, `.playwright-mcp/page-2026-05-25T18-51-45-814Z.yml`, `.playwright-mcp/page-2026-05-25T18-51-55-449Z.yml`, plus `.playwright-mcp/console-2026-05-25T18-49-36-280Z.log`.
- Related notes: OWASP Juice Shop v20.0.0 is a CTF training app with intentional Broken Authentication and Injection challenges around login; this spec deliberately pins observed behavior rather than asserting it is "correct".

## Assumptions

- The seed dataset for this Juice Shop instance has no account associated with the address `tester@example.com`. If that account is ever created, scenarios LV-208 / LV-209 / LV-210 will silently start hitting a happy path and must be revisited.
- The absence of client-side email format validation (LV-201) and password minimum-length validation (LV-202) is intentional for Juice Shop's CTF posture. These scenarios are written as "lock current behavior" until product owner confirmation (see Open Questions Q1 and Q2).
- The `<mat-error>` text rendered on the form is the authoritative user-facing message. Underlying Angular `ng-*` classes are implementation detail and are referenced only in observed evidence, never as user-facing assertions.
- An anonymous browser session begins with no session cookie, no remembered credentials, and the Login button in its initial `disabled` state.
- Submitting one set of bad credentials per session is enough to exercise the negative server path. The spec does not assume an account-lockout policy because it has not been measured (see Open Question Q4).

## Open Questions

- **Q1** — Is the absence of client-side email format validation intentional? The form accepts `@`, `notanemail`, and any non-empty string as `ng-valid`. Until confirmed, scenarios LV-201 and LV-206 are `@needs-clarification` and lock the current behavior.
- **Q2** — Is the absence of a client-side password minimum length intentional? The form accepts a single character `a` as `ng-valid`. Until confirmed, scenario LV-202 is `@needs-clarification`.
- **Q3** — Should `aria-invalid="true"` be wired onto invalid fields? Today, only the Angular `ng-invalid` class is present; assistive tech relying on `aria-invalid` will not detect the per-field invalid state, although `<mat-error>` text is still read out via `aria-describedby`. This is the one finding with realistic WCAG 2.1 4.1.2 implications.
- **Q4** — Does `POST /rest/user/login` rate-limit or lock the account after N consecutive 401s, and does the UI message change in that state? Not exercised because of the shared-environment side-effect risk.
- **Q5** — How does the form handle whitespace-only input in either field? Not exercised; recorded for a focused follow-up session.
- **Q6** — Is the `Failed to load resource: ... 401 (Unauthorized)` console line on a failed login acceptable noise, or should the HTTP client wrap expected non-2xx responses to keep the console clean? This affects monitoring tools that count console errors.

## Potential Defects or Ambiguities

- **PD-1 (Accessibility)** — Invalid form fields are marked with Angular's `ng-invalid` class but never receive `aria-invalid="true"`. Realistic WCAG 2.1 4.1.2 ("Name, Role, Value") gap. Tied to LV-205 via `@potential-defect @a11y`. Severity: Medium.
- **PD-2 (UX/Mobile)** — The Email input has `type="text"` rather than `type="email"`. Mobile keyboards will not show the email-optimized layout, and browsers will not apply native format validation. Tied to LV-206 via `@potential-defect`. Severity: Low. Almost certainly intentional for Juice Shop's Injection challenges.
- **PD-3 (Console noise)** — A failed login surfaces as `Failed to load resource: ... 401 (Unauthorized)` in the browser console. The user-facing `<mat-error>` is correct; the console line is unhandled HTTP-error noise that inflates console error counts in monitoring. Tied to LV-207 via `@potential-defect`. Severity: Low. Marked Do Not Automate until Q6 is resolved.

## Scenarios

### Scenario: Login page initial state is empty and not submittable

**Scenario ID:** LV-204
**Tags:** `@ui` `@smoke` `@login` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Smoke test of the login entry point; cheap to assert and prevents accidental regressions to the form's default state.

#### Given

- An anonymous user opens the login page.

#### When

- No interaction has occurred yet.

#### Then

- The Email field is empty.
- The Password field is empty.
- The Login button is disabled.
- No required-field error message is visible.
- No server error message is visible.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Email | (empty) | N/A | Initial state |
| Password | (empty) | N/A | Initial state |

#### Observed Evidence

- Step 2 of the Action Timeline in the login-validation session report: initial DOM read showed `#email.value === ""`, `#password.value.length === 0`, `#loginButton.disabled === true`, and zero `<mat-error>` rendered.

#### Notes

- Login button disable state is driven by the DOM `disabled` property here, in contrast with the catalog's paginator nav buttons, which use `aria-disabled` (recorded as anomaly B-08 in the predecessor session).

---

### Scenario: Required-field error appears after blurring an empty field

**Scenario ID:** LV-203
**Tags:** `@ui` `@negative` `@login` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Foundational required-validation contract. Failure means a regression in the form's most basic validator.

#### Given

- An anonymous user is on the login page with both fields empty.

#### When

- The user focuses the `<field>` field and then blurs it without typing.

#### Then

- The error message `<message>` is displayed.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| field | Email | Tester | Use to derive the focus target |
| field | Password | Tester | Use to derive the focus target |
| message | "Please provide an email address." | App-generated | When field = Email |
| message | "Please provide a password." | App-generated | When field = Password |

#### Observed Evidence

- Steps 3 and 4 of the Action Timeline: empty Email blur produced `<mat-error>` "Please provide an email address."; subsequent empty Password blur additionally produced `<mat-error>` "Please provide a password.".

#### Notes

- Both errors can coexist when both fields are touched while empty.

---

### Scenario Outline: Email field accepts any non-empty value as syntactically valid

**Scenario ID:** LV-201
**Tags:** `@ui` `@login` `@negative` `@needs-clarification` `@potential-defect`
**Automation Priority:** High
**Priority Rationale:** Pins anomaly L-01 ("no client-side email format validation"). Locks current behavior until product owner confirms intent (Open Question Q1). Failure means a real format validator was added.

#### Given

- An anonymous user is on the login page.

#### When

- The user types `<email_value>` into the Email field and blurs it.

#### Then

- The Email field is considered valid by the form.
- No email-format error message is displayed.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email_value | `@` | Tester | Single character that is structurally not an email |
| email_value | `notanemail` | Tester | No `@`, no domain |
| email_value | `tester@example.com` | Tester | Syntactically valid but not a real account |

#### Observed Evidence

- Steps 5, 6, and 7 of the Action Timeline: each input value produced `#email.classList = ng-touched ng-dirty ng-valid` and no email-related `<mat-error>` was rendered.

#### Notes

- "Considered valid by the form" is the user-facing assertion. The underlying Angular class is implementation detail and not part of the Then step.

---

### Scenario: Password field accepts a single-character value as syntactically valid

**Scenario ID:** LV-202
**Tags:** `@ui` `@login` `@negative` `@needs-clarification` `@potential-defect`
**Automation Priority:** High
**Priority Rationale:** Pins anomaly L-02 ("no password minimum length"). Locks current behavior until Q2 is decided. Failure means a minimum-length rule was added.

#### Given

- An anonymous user is on the login page with a syntactically valid email already entered.

#### When

- The user types a single-character password.

#### Then

- The Password field is considered valid by the form.
- The Login button becomes enabled.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email | `tester@example.com` | Tester | Sets up a valid-form Email so Login enablement depends only on Password |
| password | `a` | Tester | One character |

#### Observed Evidence

- Step 8 of the Action Timeline: `#password.classList` became `ng-touched ng-dirty ng-valid`, no `<mat-error>` rendered, `#loginButton.disabled === false`.

#### Notes

- This scenario pairs naturally with LV-201; together they show that "non-empty" is the only client-side validator on this form.

---

### Scenario: Failed login displays a generic, user-enumeration-safe error

**Scenario ID:** LV-208
**Tags:** `@ui` `@negative` `@login` `@security` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Anti-user-enumeration regression guard. A change to a more specific message ("user not found" or "wrong password for this user") would leak information about which accounts exist.

#### Given

- An anonymous user is on the login page.

#### When

- The user submits a syntactically valid email and an arbitrary password that do not match any account.

#### Then

- The form displays the error message "Invalid email or password.".
- The error message does not single out which of the two fields was wrong.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email | `tester@example.com` | Tester | Syntactically valid; not a real account |
| password | `a` | Tester | One character |

#### Observed Evidence

- Step 9 of the Action Timeline: after clicking Login, the `<mat-error>` set contained exactly the text "Invalid email or password.".

#### Notes

- The text must remain generic. Any future change that surfaces the specific failure should be reviewed for user-enumeration risk before merging.

---

### Scenario: Failed login keeps the user on the login page

**Scenario ID:** LV-209
**Tags:** `@ui` `@negative` `@login` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Locks the expected behavior on the negative path. A redirect on failure would be both confusing UX and potentially a redirect-target leak.

#### Given

- An anonymous user is on the login page.

#### When

- The user submits credentials that the backend rejects.

#### Then

- The browser remains on the login URL.
- The Login button is left enabled so the user can correct the inputs and retry without re-touching.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email | `tester@example.com` | Tester | Unregistered |
| password | `a` | Tester | Arbitrary |

#### Observed Evidence

- Step 9: URL stayed at `#/login`; `#loginButton.disabled === false` after the 401 response.

#### Notes

- "Login URL" is `#/login` for this Angular app; tests should assert the current URL ends with `#/login`.

---

### Scenario: Failed login posts to the auth endpoint exactly once and receives 401

**Scenario ID:** LV-210
**Tags:** `@api` `@negative` `@login` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Pins the auth endpoint and the negative-path response code. Detects an unintentional retry storm, a method change, or an endpoint rename.

#### Given

- An anonymous user is on the login page with both fields populated.

#### When

- The user clicks Login once with credentials that do not match any account.

#### Then

- Exactly one `POST` request is sent to `/rest/user/login`.
- That request returns HTTP 401 Unauthorized.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email | `tester@example.com` | Tester | Unregistered |
| password | `a` | Tester | Arbitrary |

#### Observed Evidence

- Step 10: `browser_network_requests` filtered to `/rest/user/login` returned one entry: `POST http://127.0.0.1:3000/rest/user/login → 401 Unauthorized`.

#### Notes

- "Exactly once" is intentional: the form should not auto-retry on 401.

---

### Scenario: Password visibility toggle flips input type and accessible label

**Scenario ID:** LV-211
**Tags:** `@ui` `@login` `@a11y` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Locks both the visibility-toggle behavior and its accessible label, which screen readers rely on to announce the current state.

#### Given

- An anonymous user is on the login page with a password value already entered.

#### When

- The user clicks the password visibility toggle button.

#### Then

- The Password field's input type changes from masked to visible (or vice versa).
- The toggle button's accessible label updates to describe the new action: "Button to hide the password" when the password is currently visible, "Button to display the password" when it is currently masked.
- The Password field's value is preserved across the toggle.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| password | `a` | Tester | Any non-empty value works; one character is enough |

#### Observed Evidence

- Steps 11 and 12: clicking the eye flipped `#password.type` between `password` and `text` and flipped the button's `aria-label` between display and hide values; `#password.value` was unchanged on both toggles.

#### Notes

- The visible password text on screen during the visible state is sensitive: tests must not snapshot or log it.

---

### Scenario: Remember-me checkbox toggles on click

**Scenario ID:** LV-212
**Tags:** `@ui` `@login` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Cheap toggle assertion. Deeper "does Remember me actually persist a session" requires authenticated flow and is out of scope here (see Open Questions).

#### Given

- An anonymous user is on the login page with the Remember-me checkbox in its initial unchecked state.

#### When

- The user clicks the Remember-me checkbox label.

#### Then

- The Remember-me checkbox becomes checked.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Pure UI toggle |

#### Observed Evidence

- Steps 13 and 14: initial state was `.checked === false`; clicking the label changed it to `.checked === true`.

#### Notes

- The test must click the label, not the underlying `<input>`. Material's styled overlay swallows clicks targeted at the raw checkbox element.

---

### Scenario: Login page exposes a Forgot-password link

**Scenario ID:** LV-213
**Tags:** `@ui` `@login` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Cheap link-contract assertion. Functional behavior at the target route is out of scope for this feature.

#### Given

- An anonymous user is on the login page.

#### When

- The user inspects the "Forgot your password?" link.

#### Then

- The link points to the forgot-password route (`#/forgot-password`).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Static markup assertion |

#### Observed Evidence

- Login page snapshot recorded in the predecessor App Reconnaissance session: the "Forgot your password?" link had `/url: "#/forgot-password"`.

#### Notes

- Behavior at `#/forgot-password` belongs to its own future feature spec.

---

### Scenario: Login page exposes a Register link

**Scenario ID:** LV-214
**Tags:** `@ui` `@login` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Cheap link-contract assertion paired with LV-213.

#### Given

- An anonymous user is on the login page.

#### When

- The user inspects the "Not yet a customer?" link.

#### Then

- The link points to the register route (`#/register`).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Static markup assertion |

#### Observed Evidence

- Login page snapshot recorded in the predecessor App Reconnaissance session: the "Not yet a customer?" link had `/url: "#/register"`.

#### Notes

- Behavior at `#/register` belongs to its own future feature spec.

---

### Scenario: Invalid login fields do not expose `aria-invalid` to assistive tech

**Scenario ID:** LV-205
**Tags:** `@ui` `@a11y` `@login` `@potential-defect` `@needs-clarification`
**Automation Priority:** Medium
**Priority Rationale:** Pins the observed accessibility gap (PD-1) as "lock current behavior" until product owner decides whether to wire `aria-invalid`. WCAG 2.1 4.1.2 implication; should not silently regress further.

#### Given

- An anonymous user is on the login page.

#### When

- The user focuses an empty required field and then blurs it without typing.

#### Then

- The field is in an invalid state as observed by the form.
- The field does not expose `aria-invalid="true"` to assistive tech.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| field | Email | Tester | Either Email or Password works for this assertion |
| field | Password | Tester | Either Email or Password works for this assertion |

#### Observed Evidence

- Steps 3 and 4: empty-blur on Email and Password produced the `ng-invalid` class but `getAttribute("aria-invalid")` returned `null` in both cases.

#### Notes

- This scenario is the only one in the spec that asserts on a low-level attribute, because the assertion is itself about an accessibility attribute. The behavioral framing in Given/When/Then keeps the user value visible: assistive tech does not learn that the field is invalid through the standard channel.

---

### Scenario: Email field is rendered as a generic text input

**Scenario ID:** LV-206
**Tags:** `@ui` `@login` `@needs-clarification` `@potential-defect`
**Automation Priority:** Medium
**Priority Rationale:** Pins anomaly L-04 / PD-2 ("Email input is type=text"). Locks current behavior; the day Juice Shop changes the input type, this fires.

#### Given

- An anonymous user is on the login page.

#### When

- The user inspects the Email input.

#### Then

- The Email input is rendered as a generic text input rather than as an email-typed input.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Static markup assertion |

#### Observed Evidence

- Step 2: `#email.type === "text"`.

#### Notes

- Changing this would alter mobile keyboard behavior and add browser-native email validation, which would in turn invalidate scenario LV-201.

---

### Scenario: Failed login produces an unhandled 401 console line

**Scenario ID:** LV-207
**Tags:** `@ui` `@login` `@negative` `@potential-defect` `@needs-clarification` `@manual-review`
**Automation Priority:** Do Not Automate
**Priority Rationale:** Defect investigation pending Q6 (acceptable console noise). Automating this locks an outcome whose desired state is not yet decided.

#### Given

- An anonymous user is on the login page.

#### When

- The user clicks Login with credentials that the backend rejects.

#### Then

- (Currently observed) the browser console records a `Failed to load resource: the server responded with a status of 401 (Unauthorized)` line.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email | `tester@example.com` | Tester | Unregistered |
| password | `a` | Tester | Arbitrary |

#### Observed Evidence

- Step 9 / `browser_console_messages` output: 1 error message matching `/Failed to load resource.*401/`.

#### Notes

- Decision pending Q6: should the HTTP client wrap expected non-2xx responses to keep the console clean? If yes, this scenario becomes a regression target for the "no console errors on auth failure" contract. If no, this scenario is retired and the behavior is documented in the predecessor session report instead.
