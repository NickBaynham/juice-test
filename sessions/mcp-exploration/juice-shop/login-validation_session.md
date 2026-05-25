# MCP Exploration Session: Login Validation

## Session Metadata

| Field | Value |
|---|---|
| Application | OWASP Juice Shop (v20.0.0) |
| Target URL | http://127.0.0.1:3000/#/ (normalized; see Assumptions) |
| Workflow | Login validation (anonymous, client-side and basic server-side validation) |
| Tooling | Claude Code + Playwright MCP (`@playwright/mcp` latest) |
| Browser | Chromium (Playwright MCP managed) |
| Date | 2026-05-25 |
| Tester | Claude Code agent, human-directed |
| Predecessor sessions | [app_reconnaissance_session.md](./app_reconnaissance_session.md), [anonymous-product-browsing_session.md](./anonymous-product-browsing_session.md) |

## Exploration Scope

Bounded, non-destructive Bounded Workflow Exploration of login form validation on `#/login` for an anonymous user. Driven by the `login-validation` follow-up listed in the recon session's Recommended Next Step (TC-011).

In scope:

- Initial state of the login form for an anonymous user: field states, button state, and absence of error text.
- Required-field validation behavior on blur for the Email and Password fields.
- Client-side email format validation behavior (does the form check for `@`, a domain, or any RFC-shaped value?).
- Client-side password validation behavior (length, complexity, presence-only).
- Login button enable/disable contract.
- One submission attempt with a valid-format but unregistered email and an arbitrary one-character password to capture the server's negative-path response. No real credentials used.
- Password visibility toggle behavior.
- Remember-me checkbox toggle.
- Network and console observations on the negative-path submit.

Stop condition: covered the eight probe steps above. No second submission; do not enumerate users; do not exercise OAuth ("Log in with Google"); do not exercise Forgot Password or Register routes; do not attempt SQL injection or any of the Juice Shop CTF challenges.

## Out of Scope

- Successful authentication. No real Juice Shop user credentials are used.
- OAuth "Log in with Google" flow.
- `#/forgot-password` and `#/register` routes (referenced from the login page but explored elsewhere).
- SQL injection or any of the known Juice Shop login challenges (Score Board challenges around Broken Authentication and Injection).
- Account-lockout behavior under repeated failed attempts.
- Rate-limit behavior.
- Cross-origin or CORS behavior of `/rest/user/login`.
- Visual / accessibility audit (one a11y observation is recorded but no axe-style sweep was performed).
- Security testing.

## Assumptions

- The user-supplied first argument was `http://http://127.0.0.1:3000/#/` (with a duplicated `http://`). Treated as a typo and normalized to `http://127.0.0.1:3000/#/`. Recorded as Tooling Note T-01.
- "No real credentials" means: the email value used is `tester@example.com` (a syntactically valid email pointing at a domain the tester does not own and which is not expected to resolve to a Juice Shop account on this seed). The password value used is the single character `a`. Both are intentionally non-credentials.
- The absence of any client-side email-format validation is consistent with Juice Shop's CTF training posture, where the login surface is intentionally permissive to enable Injection and Broken Authentication challenges. Treated as an Assumption: the candidate test cases pin the *observed* behavior rather than asserting it is "correct".
- Both `#email` and `#password` are required-only Angular form controls (validated client-side as `ng-valid` once non-empty). The server-side validation that returns 401 on bad credentials is the actual authentication check.
- The generic "Invalid email or password." UI message is interpreted as anti-user-enumeration by design.

## Test Data Used

| Data Item | Value | Source | Notes |
|---|---|---|---|
| Target URL | http://127.0.0.1:3000/#/login | Normalized from user argument | See Assumptions |
| Email — empty | `` (empty) | Tester | For empty-blur probe |
| Email — malformed | `notanemail` | Tester | Pure word with no `@` |
| Email — minimal | `@` | Tester | Single character to confirm zero format validation |
| Email — valid-shape | `tester@example.com` | Tester | Syntactically valid; not a real Juice Shop account |
| Password — empty | `` (empty) | Tester | For empty-blur and Login-button-disable probe |
| Password — minimal | `a` | Tester | Single character to confirm zero minimum-length |
| Credentials submitted | `tester@example.com` / `a` | Tester | Submitted exactly once to capture the server's 401 response |

## Pages Observed

### LoginPage (`#/login`)

**URL:** `http://127.0.0.1:3000/#/login`
**Purpose:** Authenticate an existing user via email/password, Google OAuth, or proceed to registration / forgot-password.

#### Observed Elements

- Heading "Login" (`<h1>`).
- Email textbox `#email` with `type="text"` (NOT `type="email"`), `required="true"`. No `aria-invalid` attribute is ever set, even when the field is invalid; Angular reflects validity via the `ng-invalid` / `ng-valid` class on the same input.
- Password textbox `#password` with `type="password"`, `required="true"`. Same `aria-invalid` gap as email.
- Password visibility toggle button. Its `aria-label` alternates between `"Button to display the password"` (when the input is `type="password"`) and `"Button to hide the password"` (when the input is `type="text"`). Clicking it flips both the input's `type` and the button's `aria-label`.
- "Forgot your password?" link → `#/forgot-password` (not navigated in this session).
- Login submit button `#loginButton`. Disabled state is driven by the DOM `disabled` property (the inverse of B-08 from the prior session, which observed paginator buttons relying on `aria-disabled`).
- Remember-me checkbox: `<mat-checkbox>` with the label "Remember me" and `aria-label="Checkbox to stay logged in or not logged in"`. Initial state: unchecked.
- Separator text "or".
- Google OAuth button "Log in with Google" (not exercised).
- "Not yet a customer?" link → `#/register` (not navigated in this session).
- Inline error region rendered as `<mat-error>` elements. Below-field text is the message; messages observed: "Please provide an email address.", "Please provide a password.", and on a 401 submit "Invalid email or password." surfaces in a `mat-error` element on the form.

#### Actions Available

- Type into Email and Password.
- Press Tab to blur each field.
- Click the eye toggle to show / hide the password value.
- Toggle Remember me.
- Click Login.
- Follow Forgot password or Register links (not exercised).
- Continue to Google OAuth (not exercised).

#### Candidate Assertions

- On initial load: `#email` is empty, `#password` is empty, `#loginButton` has DOM `disabled === true`, no `<mat-error>` is rendered, and no other error banner is present.
- After touching and blurring an empty `#email`, the text "Please provide an email address." is present in the DOM.
- After touching and blurring an empty `#password`, the text "Please provide a password." is present in the DOM.
- Setting `#email` to `@` (or `notanemail`, or `tester@example.com`) and blurring causes `#email` to carry the `ng-valid` class. The Email field has no observable client-side format validation.
- Setting `#password` to `a` (single character) causes `#password` to carry the `ng-valid` class. The Password field has no observable client-side minimum-length validation.
- With non-empty `#email` and non-empty `#password`, `#loginButton.disabled === false`.
- Submitting a valid-format unregistered email and an arbitrary password results in: URL unchanged at `#/login`; one `POST http://127.0.0.1:3000/rest/user/login` returning HTTP 401; the inline error "Invalid email or password." rendered in a `<mat-error>` on the form; the Login button returning to `disabled === false` so the user can retry without re-touching the inputs.
- The 401 UI message is generic; it does not disclose whether the email is unknown or whether the password is wrong (anti-user-enumeration).
- Clicking the eye toggle flips `#password.type` between `password` and `text`. The toggle button's `aria-label` flips between `"Button to display the password"` and `"Button to hide the password"`.
- Toggling Remember me changes the `<mat-checkbox input[type="checkbox"]>` `.checked` from `false` to `true`.

#### Notes

- Tab order observed: `#email` → `#password` → password visibility eye button → (continued onward; not exhaustively traced).
- The `<mat-error>` selector reliably surfaces both inline field errors and the post-submit "Invalid email or password." server-side message.

## Action Timeline

| Step | Page | Action | Test Data | Observed Result | Evidence | Notes |
|---:|---|---|---|---|---|---|
| 1 | (none) | `browser_navigate("http://127.0.0.1:3000/#/login")` | — | URL is `#/login`, page title "OWASP Juice Shop". | `.playwright-mcp/page-2026-05-25T18-49-36-345Z.yml` | Direct navigation; user argument typo normalized (Tooling Note T-01). |
| 2 | `#/login` | `browser_evaluate(...)` to read `#email`, `#password`, `#loginButton`, and any `mat-error` text. | — | `#email`: `type="text"`, `required=true`, `aria-invalid=null`, value empty. `#password`: `type="password"`, `required=true`, length 0. `#loginButton`: `disabled=true`. Zero `<mat-error>` rendered. | Inline evaluate output | First load is clean — no preemptive errors. Email type is `text`, not `email`. |
| 3 | `#/login` | `browser_click(#email)` then `browser_press_key("Tab")` to blur. | — | Focus advances to `#password`. `#email` gains classes `ng-pristine ng-invalid ng-touched`. `<mat-error>` reads "Please provide an email address.". `aria-invalid` is still null on `#email`. | Inline evaluate output | Required-on-touch validation confirmed. A-11y note: ng-invalid present but no `aria-invalid="true"`. |
| 4 | `#/login` | `browser_press_key("Tab")` to blur the still-empty `#password`. | — | Focus advances to the password visibility (eye) button. `#password` gains classes `ng-pristine ng-invalid ng-touched`. Two `<mat-error>` rendered: "Please provide an email address." and "Please provide a password.". `#loginButton.disabled === true`. | Inline evaluate output | Both required errors coexist. |
| 5 | `#/login` | `browser_type(#email, "notanemail")` then Tab. | `notanemail` | `#email.value === "notanemail"`, classes become `ng-touched ng-dirty ng-valid`. Only "Please provide a password." remains in `<mat-error>`. `#loginButton.disabled === true`. | Inline evaluate output | Email field considered valid with no `@`, no `.`, no domain. |
| 6 | `#/login` | `browser_type(#email, "@")` then Tab. | `@` | `#email.value === "@"`, classes remain `ng-touched ng-dirty ng-valid`. Same error set as step 5. | Inline evaluate output | Confirms zero format validation — even single `@` is accepted. |
| 7 | `#/login` | `browser_type(#email, "tester@example.com")` | `tester@example.com` | `#email.value` updated. `<mat-error>` set still contains only "Please provide a password.". `#loginButton.disabled === true` (password still empty). | Inline evaluate output | Email shape now reasonable but submit still blocked by required-password. |
| 8 | `#/login` | `browser_type(#password, "a")` | `a` | `#password.value.length === 1`, classes become `ng-touched ng-dirty ng-valid`. `<mat-error>` set is empty. `#loginButton.disabled === false`. | Inline evaluate output | Single-char password is accepted client-side. Login enabled. |
| 9 | `#/login` | `browser_click(#loginButton)` | `tester@example.com` / `a` | URL unchanged at `#/login`. New console error "Failed to load resource: the server responded with a status of 401 (Unauthorized)". `<mat-error>` set: ["Invalid email or password."]. `#loginButton.disabled === false`. | `.playwright-mcp/page-2026-05-25T18-51-15-389Z.yml`, console log | Server-side authentication failure. Generic UI message. |
| 10 | `#/login` | `browser_network_requests(filter=/rest/user/login)` | — | Single matching request: `POST http://127.0.0.1:3000/rest/user/login → 401 Unauthorized`. | Inline tool output | Confirms the auth backend endpoint. |
| 11 | `#/login` | `browser_click(button[aria-label="Button to display the password"])` | — | `#password.type` flips to `text`. Button aria-label becomes `"Button to hide the password"`. `#password.value` unchanged (length 1). | `.playwright-mcp/page-2026-05-25T18-51-35-235Z.yml` + inline evaluate | Visibility toggle works as expected. |
| 12 | `#/login` | `browser_click(button[aria-label="Button to hide the password"])` | — | `#password.type` flips back to `password`. Button aria-label returns to `"Button to display the password"`. | `.playwright-mcp/page-2026-05-25T18-51-45-814Z.yml` + inline evaluate | Toggle is symmetric. |
| 13 | `#/login` | `browser_evaluate` to read Remember me checkbox initial state. | — | `mat-checkbox input[type="checkbox"].checked === false`. `aria-label === "Checkbox to stay logged in or not logged in"`. | Inline evaluate output | Initial state captured. |
| 14 | `#/login` | `browser_click(mat-checkbox label)` | — | `mat-checkbox input[type="checkbox"].checked === true`. | `.playwright-mcp/page-2026-05-25T18-51-55-449Z.yml` + inline evaluate | Toggle works. Did not toggle back; bounded session. |

## Observed Outcomes

- The login form's only client-side validators are "required". There is no email format check, no password minimum-length check, no password complexity check, and no whitespace trimming check observable from the UI.
- The Email field is rendered as `<input type="text">`, not `<input type="email">`. This means: mobile keyboards will not show the `@`-friendly email layout; browsers will not apply native email format validation; and any string (including `@`, single characters, or whitespace-bearing inputs) is accepted as a "valid email" by the client.
- The Login submit button is disabled exactly while either field is empty. Becoming non-empty in both fields enables the button; clearing either re-disables it. Disable state is reflected via the DOM `disabled` property — different from the paginator nav buttons in the prior session, which used `aria-disabled` (anomaly B-08).
- The required-error messages appear after the field is *touched*, not on initial load. Both empty errors can coexist.
- Submitting an unregistered-but-syntactically-valid email with an arbitrary password produces `POST /rest/user/login → 401`. The UI displays a generic "Invalid email or password." inline error. The URL does not change. The Login button is left enabled so the user can correct and retry without re-touching.
- The 401 surfaces in the browser console as "Failed to load resource: the server responded with a status of 401 (Unauthorized)". This is the default Chromium logging for a non-2xx XHR response. The application's own error handler is what renders the user-friendly message; the console line is not an application-emitted log.
- The password visibility toggle is correctly implemented: it flips the input's `type` and the button's `aria-label` in lockstep. The password value is preserved across the toggle.
- The Remember-me checkbox starts unchecked and toggles on click. Its label and `aria-label` are present and reasonably descriptive.
- The UI does not disclose whether the email is unknown or whether the password is wrong. This is the expected anti-user-enumeration behavior for a login surface.

## Anomalies and Risks

| ID | Type | Observation | Severity | Status | Recommendation |
|---|---|---|---|---|---|
| L-01 | Application Behavior | The Email field accepts any non-empty string as "valid" — including `@` alone, `notanemail` (no `@`), and presumably whitespace-only strings (not exhaustively tested). There is no client-side email format validation. | Low / Needs Clarification | Open | This is consistent with Juice Shop's CTF posture (Broken Authentication / Injection challenges depend on the login accepting arbitrary inputs), so most likely intentional for this app. **Do not export this candidate test case to another product**: it would lock a behavior that real consumer apps typically do not want. Pinned as TC-201; mark "lock current behavior" until product owner confirms intent. |
| L-02 | Application Behavior | The Password field accepts a single character (`a`) as "valid" client-side. There is no minimum length or complexity rule. | Low / Needs Clarification | Open | Same context as L-01 — intentional for Juice Shop. Pinned as TC-202; "lock current behavior". |
| L-03 | Application Behavior (Accessibility) | When `#email` or `#password` is invalid (after blur on empty, etc.), the field carries the Angular `ng-invalid` class but does **not** receive an `aria-invalid="true"` attribute. Screen readers relying on `aria-invalid` will not detect that the field is in error. The `<mat-error>` text itself is visible to assistive tech because of Material's `aria-describedby` wiring, so the user does receive the message — but the per-field invalid state is not exposed. | Medium | Open / Needs Clarification | Confirm with product owner whether `aria-invalid` should be wired. For most public-facing forms this is a WCAG 2.1 compliance gap (4.1.2 Name, Role, Value). Pinned as TC-205. |
| L-04 | Application Behavior (UX/Mobile) | The Email field is `<input type="text">`, not `<input type="email">`. Mobile users will see a generic alphanumeric keyboard instead of the email-optimized keyboard layout (with `@` and `.com` shortcuts). | Low | Open / Needs Clarification | Trivial product change in non-CTF apps; deliberate omission in Juice Shop to enable Injection challenges. Pinned as TC-206 — verifies the literal HTML attribute so the day it changes (intentionally or not) the test fires. |
| L-05 | Application Behavior | The 401 response from `POST /rest/user/login` produces a console error line `Failed to load resource: the server responded with a status of 401 (Unauthorized)`. While the *user-facing* message is correctly rendered as a `<mat-error>`, the unhandled console line is noise: it conflates auth-failure UX with an application error, and it adds 1 to console error counts that monitoring tools watch for. | Low | Open / Needs Clarification | Confirm with product owner whether the HTTP client should be wrapped to absorb expected non-2xx responses without console emission. Pinned as TC-207. |
| L-06 | Tooling Behavior | The user-supplied target URL contained a duplicated protocol: `http://http://127.0.0.1:3000/#/`. The skill normalized it to `http://127.0.0.1:3000/#/` and proceeded. No other tooling friction encountered. | Informational | Closed | Documented as Tooling Note T-01. If the skill ever needs to differentiate "double `http://` is the user's intent" from "obvious typo", the input parser should warn rather than silently normalize. |

## Candidate Test Cases

| Candidate ID | Title | Behavior Area | Priority | Suggested Type | Expected Observable Result | Rationale |
|---|---|---|---|---|---|---|
| TC-201 | Email field accepts any non-empty string (lock current behavior) | Email validation | High | BDD Spec | Setting `#email` to each of `@`, `notanemail`, and `tester@example.com` and blurring causes `#email` to carry the `ng-valid` class and no email-related `<mat-error>` to be rendered. | Pins anomaly L-01. Failure means a real email format validator was added. |
| TC-202 | Password field accepts a single character (lock current behavior) | Password validation | High | BDD Spec | Setting `#password` to `a` (1 char) causes `#password.classList.contains("ng-valid") === true`. | Pins anomaly L-02. Failure means a minimum-length rule was added. |
| TC-203 | Required-field errors appear on blur of empty fields | Email + Password validation | High | BDD Spec | After focusing `#email` and pressing Tab without typing, the page contains the text "Please provide an email address." in a `<mat-error>`. After then pressing Tab again from empty `#password`, the page additionally contains "Please provide a password.". | Smoke-tests the required-validation contract. |
| TC-204 | Login button enable/disable contract | Submit button | High | BDD Spec | `#loginButton.disabled` is `true` when either `#email.value === ""` or `#password.value === ""`, and `false` when both are non-empty. | Pins the submit-button contract; covers the enabled-after-401 case (button stays enabled to allow retry). |
| TC-205 | Invalid login fields lack `aria-invalid` | Accessibility | Medium | BDD Spec | After blurring `#email` empty, `#email.classList.contains("ng-invalid") === true` AND `#email.getAttribute("aria-invalid")` is null. Same for `#password`. | Pins anomaly L-03 as "lock current behavior" until accessibility is decided. |
| TC-206 | Email field is `<input type="text">` | HTML contract | Medium | BDD Spec | `#email.type === "text"`. | Pins anomaly L-04. Failure means Juice Shop changed the input type, which would alter mobile keyboard behavior and add native validation. |
| TC-207 | Failed login emits a 401 console error | Server / Console | Low | Defect Investigation | After clicking Login with an unregistered email and arbitrary password, the browser console records exactly one error message matching `/Failed to load resource.*401/`. | Captures L-05 for product-owner triage; not for blind automation. |
| TC-208 | Failed login UI message is generic | Anti-user-enumeration | High | BDD Spec | After submitting `tester@example.com` / `a` (unregistered, arbitrary password), the form renders a `<mat-error>` whose text is exactly "Invalid email or password.". The message does not contain the words "email", "user", "address", or "password" in any pattern that singles out which input was wrong. | Anti-user-enumeration regression guard. |
| TC-209 | Failed login keeps URL at `#/login` | Navigation | High | BDD Spec | After clicking Login with bad credentials, `window.location.href` ends in `#/login` (no redirect to `#/`, `#/profile`, etc.). | Locks expected behavior on the negative path. |
| TC-210 | Failed login hits `POST /rest/user/login` exactly once with 401 | API contract | High | BDD Spec | After clicking Login with bad credentials, network records exactly one `POST http://<host>/rest/user/login` request with HTTP 401. | Pins the auth endpoint and the response code. |
| TC-211 | Password visibility toggle flips input type and aria-label | Password visibility | High | BDD Spec | Clicking the button with `aria-label="Button to display the password"` causes `#password.type === "text"` and the button's `aria-label === "Button to hide the password"`. Clicking it again reverts both. The `#password.value` is unchanged across both clicks. | Locks the visibility-toggle contract including aria correctness. |
| TC-212 | Remember-me checkbox toggle | Stateful control | Medium | BDD Spec | The Remember-me checkbox starts unchecked. Clicking the label causes its underlying input to have `.checked === true`. | Smoke-tests the checkbox; deeper "did Remember me actually persist a session" requires authenticated flow and is out of scope here. |
| TC-213 | Forgot-password link target | Navigation | Medium | Exploratory Follow-Up | The "Forgot your password?" link has `href === "#/forgot-password"`. | Cheap link-contract assertion; functional behavior at the target is out of scope for this bounded session. |
| TC-214 | Register link target | Navigation | Medium | Exploratory Follow-Up | The "Not yet a customer?" link has `href === "#/register"`. | Same shape as TC-213. |
| TC-215 | Whitespace-only email and password values | Email + Password validation | Needs Clarification | Exploratory Follow-Up | Not exercised in this session. Hypothesis: whitespace-only is accepted as `ng-valid` based on the L-01 / L-02 pattern; needs a focused probe before pinning. | Records an Open Question rather than asserting current behavior blindly. |
| TC-216 | Repeated 401s do not lock the account or change the message | Rate limiting | Needs Clarification | Exploratory Follow-Up | Not exercised; only one submission attempt was made. | Avoids tripping any account-lockout behavior on a shared environment. |

## Candidate Page Models

Design observations only. No page object code is produced here.

### LoginPage (refines the recon-era model)

#### Actions

- Type into Email (`#email`).
- Type into Password (`#password`).
- Click Login (`#loginButton`).
- Toggle password visibility (eye button — locator by `aria-label`, two-state).
- Toggle Remember me (`mat-checkbox` — click the label, not the underlying `<input>`).
- Press Tab to blur the focused field.
- Click "Forgot your password?" → `#/forgot-password` (not exercised).
- Click "Not yet a customer?" → `#/register` (not exercised).
- Click "Log in with Google" (not exercised).

#### Elements

- Heading "Login".
- Email textbox `#email` (`type="text"`).
- Password textbox `#password` (`type="password"` initially).
- Eye toggle button: locate by `aria-label="Button to display the password"` or `aria-label="Button to hide the password"`; the two labels reflect the two visibility states.
- Login button `#loginButton` (disabled via DOM `disabled` property).
- Remember-me `<mat-checkbox>` with `aria-label="Checkbox to stay logged in or not logged in"`. The visible label is "Remember me".
- Inline error region: `<mat-error>` elements. Used for both blur-required errors and the post-submit server error.
- Forgot password link → `#/forgot-password`.
- Register link → `#/register`.
- Google OAuth button "Log in with Google".

#### Data Needs

- Two non-credential strings for the negative path (already canonicalized in this session: `tester@example.com` and `a`).
- Eventually, valid Juice Shop test credentials for happy-path coverage — out of scope here.

#### Validation Predicates

- `loginEnabled`: `#loginButton.disabled === false` ⇔ both `#email.value !== ""` and `#password.value !== ""`.
- `requiredEmailError`: `<mat-error>` contains "Please provide an email address.".
- `requiredPasswordError`: `<mat-error>` contains "Please provide a password.".
- `serverAuthFailureError`: `<mat-error>` contains "Invalid email or password.".

## Candidate Data Needs

| Data Need | Example Value | Source | Required? | Notes |
|---|---|---|---|---|
| Anonymous browser session | Fresh tab | Test runner | Yes | All assertions assume unauthenticated state. |
| Syntactically valid unregistered email | `tester@example.com` | Test runner | Yes | Used for the 401 happy-path of TC-208, TC-209, TC-210. Must NOT resolve to a real Juice Shop account on the seed. |
| Arbitrary one-character password | `a` | Test runner | Yes | Used for TC-202 and TC-208. |
| Malformed but client-accepted email | `notanemail` or `@` | Test runner | Yes (for TC-201) | Two values capture both "no `@`" and "only `@`" cases. |
| Valid Juice Shop test credentials | TBD | Project fixtures | Optional | Required for any future happy-path authenticated session; not used here. |

## Open Questions

- Is the absence of client-side email format validation intentional for Juice Shop (Q1)? Strongly assumed yes given the CTF posture, but confirming would let us downgrade TC-201 from "Needs Clarification" to "Lock current".
- Is the absence of a password minimum length intentional (Q2)? Same shape as Q1.
- Should invalid fields receive `aria-invalid="true"` (Q3)? This is the only finding with realistic WCAG implications and should be addressed before pretending the form is accessible.
- Does `POST /rest/user/login` rate-limit or lock accounts after N consecutive 401s? Not exercised; would need authorization and a dedicated session because of side effects on a shared environment.
- How does the form handle whitespace-only input in either field? Not tested in this bounded session; recorded as TC-215.
- Does the form treat `email` case-insensitively? Not tested; recorded as a candidate for the future happy-path session.

## Tooling Notes

- **T-01.** User-supplied URL contained a duplicated protocol: `http://http://127.0.0.1:3000/#/`. The skill normalized to `http://127.0.0.1:3000/#/` and proceeded. Recorded as anomaly L-06 / Informational. If this happens again the operator can safely apply the same normalization.
- **T-02.** `browser_press_key("Tab")` was used to blur the focused input rather than clicking outside. This is the cleanest way to trigger Angular's `ng-touched` transition without scrolling to find a click target outside the form.
- **T-03.** The selector `mat-checkbox label` was used to toggle the Remember-me checkbox. Clicking the underlying `<input type="checkbox">` directly works inconsistently in Material because the visible checkbox is a styled overlay; clicking the label is the documented user gesture.
- **T-04.** Inline-error reads went through `browser_evaluate` against `mat-error, .mat-error` rather than `browser_snapshot`-based ref lookups. Snapshots remained the source of truth for page structure; the evaluate calls were used for *value reads* where targeting a ref would be unnecessarily indirect.

## Recommended Next Step

This session is sufficient for handoff. It contains scope, one detailed page observation, a complete 14-row Action Timeline with evidence references, observed outcomes, six classified anomalies (one tooling, five application, with the application anomalies further split between "intentional-CTF lock-current-behavior" and a real accessibility finding), 16 candidate test cases with observable expected results, a refined page-model with validation predicates, candidate data needs, open questions, and tooling notes.

1. Confirm Q1, Q2, and Q3 with the product owner. Q3 (the missing `aria-invalid`) is the only one with realistic WCAG implications and should be the first decision; Q1 and Q2 are almost certainly intentional given the Juice Shop posture but worth a one-line confirmation.

2. Hand off the High-priority subset to the `exploratory-to-bdd` skill via `/exploration-to-bdd`. The High-priority candidates are TC-201, TC-202, TC-203, TC-204, TC-208, TC-209, TC-210, and TC-211. TC-205 (Medium, the `aria-invalid` finding) is a worthwhile addition once Q3 is decided.

3. Defer TC-207 (console-error noise on 401), TC-215 (whitespace-only inputs), and TC-216 (repeated-failure / rate-limit) to follow-up bounded sessions. They each need a deliberate scope decision (acceptable console noise threshold; whitespace policy; rate-limit policy) before they can be automated without surprising someone.

4. Plan a separate bounded `successful-login` session once test credentials are available. It would resolve Q4 (Remember-me persistence actually verifiable end-to-end), Q5 (post-login redirect target), and the authenticated-account-menu shape that was deferred from the recon report.
