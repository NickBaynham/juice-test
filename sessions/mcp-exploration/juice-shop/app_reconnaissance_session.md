# MCP Exploration Session: App Reconnaissance

## Session Metadata

| Field | Value |
|---|---|
| Application | OWASP Juice Shop (v20.0.0) |
| Target URL | http://127.0.0.1:3000/#/ |
| Workflow | App Reconnaissance (bounded) |
| Tooling | Claude Code + Playwright MCP (`@playwright/mcp` latest) |
| Browser | Chromium (Playwright MCP managed) |
| Date | 2026-05-25 |
| Tester | Claude Code agent, human-directed |

## Exploration Scope

Bounded, non-destructive reconnaissance of the application as an anonymous, logged-out user. Goal: identify major pages, navigation paths, primary forms, visible auth surface, language/locale controls, and risk areas. Produce a candidate workflow list small enough to drive follow-up Bounded Workflow Exploration sessions. No data submission, no destructive actions, no authentication attempts.

In scope:

- Landing page / product catalog.
- Top header (search, account, basket, language).
- Side navigation drawer (all primary routes).
- Login page (read-only inspection of form).
- Contact / Customer Feedback page (read-only inspection).
- Score Board page (CTF challenges page exposed to anonymous users).
- Header-visible state changes (basket count badge, account state).
- Backend API endpoints incidentally observed in network traffic.

## Out of Scope

- Authentication. No login attempts, registration attempts, or OAuth flows.
- Form submission. No feedback submission, no add-to-basket, no checkout.
- Admin / Administration section routing (`#/administration`). Mentioned in challenges but intentionally not visited.
- Chatbot interaction (`#/chatbot`).
- About Us (`#/about`), Photo Wall (`#/photo-wall`), Forgot Password (`#/forgot-password`), Register (`#/register`).
- Language switching to non-English locales.
- Direct API probing beyond what the UI naturally triggers.
- Any of the OWASP Juice Shop hacking challenges. This is a recon session, not a CTF attempt.
- Destructive actions on shared environment.

## Assumptions

- The application is the standard OWASP Juice Shop CTF training app, given the title, v20.0.0 footer, and the Score Board challenge tracker found at `#/score-board`.
- The instance is a local dev instance on `127.0.0.1:3000`. No production credentials, customer data, or PII is expected.
- The currency symbol `¤` rendered next to prices is a placeholder for an unspecified currency. Treated as a design observation, not a defect.
- Anonymous users can reach `#/score-board` directly. This is intentional in v20 of Juice Shop; in earlier versions the Score Board was hidden by design and discovering it was itself a challenge.

## Test Data Used

| Data Item | Value | Source | Notes |
|---|---|---|---|
| Target URL | http://127.0.0.1:3000/#/ | User-provided | Local Juice Shop instance |
| Auth credentials | None | N/A | No authentication attempted |
| Search query | None | N/A | Search input opened but not submitted |
| Feedback comment | None | N/A | Form inspected, not submitted |
| CAPTCHA value displayed on feedback page | `1+1-7` | App-generated | Read-only observation only; not submitted |

## Pages Observed

### Landing Page / Product Catalog

**URL:** `http://127.0.0.1:3000/#/`
**Purpose:** Display the product catalog ("All Products") in a paginated grid. Acts as the home page for anonymous users.

#### Observed Elements

- Header: Open Sidenav (hamburger) button, OWASP Juice Shop brand link ("Back to homepage"), Open Search button + search textbox, Account button, Shopping Cart button with badge ("Your Basket 0"), Language selection button ("EN").
- Product grid: 15 products per page in cards. Each card has product image, product name, price (e.g., `1.99¤`), and an "Add to Basket" button.
- Pagination control: "Items per page: 15", status text "1 – 15 of 46", Previous (disabled), Next (enabled).
- Some products carry an "Only 1 left" complementary badge (e.g., "Best Juice Shop Salesman Artwork" at 5000¤, "Juice Shop 'Permafrost' 2020 Edition" at 9999.99¤).
- Tooltip "Click for more information" appears for product clicks.

#### Actions Available

- Click a product card to open its detail view.
- Click "Add to Basket" on any product (not exercised; requires auth in Juice Shop).
- Open / close the side navigation drawer.
- Open the search input and type a query.
- Open the account menu.
- Open the shopping cart panel.
- Open the language selection menu.
- Change items-per-page count.
- Navigate to next/previous page in the catalog.

#### Candidate Assertions

- Page title is "OWASP Juice Shop".
- The product grid renders 15 cards on the first page.
- The pagination status reads "1 – 15 of 46".
- The basket badge reads "0" for a fresh anonymous session.
- The "Previous page" button is disabled on page 1.
- The "Next page" button is enabled on page 1.

#### Notes

- The price unit `¤` (generic currency symbol) is rendered consistently. Whether this is intended branding or an unspecified-locale placeholder is an open question.

### Side Navigation Drawer

**URL:** Overlay opened from `#/` (no dedicated URL).
**Purpose:** Primary navigation drawer exposing key routes and external links.

#### Observed Elements

- Heading: "OWASP Juice Shop".
- Section: Contact.
  - Link "Customer Feedback" -> `#/contact`.
  - Link "AI Chat" (badged "Improved") -> `#/chatbot`.
- Section: Company.
  - Link "About Us" -> `#/about`.
  - Link "Photo Wall" -> `#/photo-wall`.
- Standalone link: "Score Board" -> `#/score-board`.
- External link: "GitHub" -> `./redirect?to=https://github.com/juice-shop/juice-shop`.
- Footer: "OWASP Juice Shop v20.0.0".

#### Actions Available

- Navigate to any of the above routes.
- Follow the external GitHub link via the in-app `/redirect?to=...` indirection.

#### Candidate Assertions

- Sidenav exposes seven primary nav targets, including Score Board.
- The GitHub link is wrapped in an internal `redirect?to=...` indirection rather than a direct `https://github.com/...` href.

#### Notes

- The `redirect?to=...` indirection is the Juice Shop "open redirect" surface. It is a known intentional vulnerability in the training app and is recorded here only as a risk-area observation.

### Account Menu (Anonymous)

**URL:** Overlay opened from `#/` (no dedicated URL).
**Purpose:** Reveal authentication-related actions to the user.

#### Observed Elements

- Single menu item: "Login" -> `#/login`.

#### Actions Available

- Navigate to Login.

#### Candidate Assertions

- When the user is not authenticated, the account menu contains exactly one item: "Login".
- "Logout", "Profile", "Orders", and similar entries should be absent in anonymous state.

#### Notes

- Did not log in. Authenticated menu contents (Profile, Orders, Logout, etc.) are an open question for a follow-up authenticated session.

### Login Page

**URL:** `http://127.0.0.1:3000/#/login`
**Purpose:** Authenticate an existing user via email/password, Google OAuth, or proceed to registration.

#### Observed Elements

- Heading: "Login".
- Email textbox (required, label "Email *").
- Password textbox (required, label "Password *") with a "Button to display the password" toggle (eye icon).
- "Forgot your password?" link -> `#/forgot-password`.
- "Log in" submit button. Observed in disabled state when fields are empty.
- "Remember me" checkbox.
- Separator text: "or".
- "Log in with Google" button.
- "Not yet a customer?" link -> `#/register`.

#### Actions Available

- Type email and password and submit.
- Toggle password visibility.
- Check "Remember me".
- Continue to Google OAuth.
- Navigate to Register.
- Navigate to Forgot Password.

#### Candidate Assertions

- The "Log in" button is disabled when both fields are empty.
- The page exposes exactly one primary credential form plus one OAuth option ("Log in with Google").
- The form provides a password-visibility toggle.

#### Notes

- No credentials were submitted. Validation behavior (invalid email format, missing password, locked accounts) is an open question for a follow-up Login bounded exploration.

### Customer Feedback Page

**URL:** `http://127.0.0.1:3000/#/contact`
**Purpose:** Allow a user to submit a star-rated comment with a CAPTCHA challenge.

#### Observed Elements

- Heading: "Customer Feedback".
- Comment textbox (placeholder "What did you like or dislike?"), with a "0/160" character counter visible.
- Rating slider, currently set to "1".
- CAPTCHA prompt: literal text "CAPTCHA: What is", followed by a `<code>` block containing `1+1-7`, followed by "?".
- "Result" textbox (required, placeholder "Please enter the result of the CAPTCHA.").
- "Submit" button observed in disabled state.

#### Actions Available

- Type a comment up to 160 characters.
- Adjust the star rating via the slider.
- Type the CAPTCHA arithmetic result.
- Submit the form.

#### Candidate Assertions

- The comment field caps at 160 characters (asserted by visible counter, not yet by behavior).
- The submit button is disabled until required fields are populated.
- CAPTCHA presents a simple arithmetic expression rendered inside a `<code>` element.

#### Notes

- The CAPTCHA expression observed (`1+1-7 = -5`) is unusual for a customer-facing form; it is acceptable input for a known CTF training surface. Recorded as an assumption rather than a defect.

### Score Board

**URL:** `http://127.0.0.1:3000/#/score-board`
**Purpose:** Display the Juice Shop CTF challenge catalog, grouped by OWASP risk category, with progress indicators per challenge.

#### Observed Elements

- Category filter buttons across the top: All, Broken Access Control, XSS, Observability Failures, Improper Input Validation, Unvalidated Redirects, Vulnerable Components, Broken Authentication, Security through Obscurity, Insecure Deserialization, Broken Anti Automation, Injection, Sensitive Data Exposure, Security Misconfiguration, Cryptographic Issues, Miscellaneous, XXE.
- "Hide disabled challenges" button.
- A long list of challenge cards. Each card shows a category label, a descriptive challenge prompt, and (for multi-step challenges) progress like `0/3`, `0/4`, `0/5`, `0/6`.
- Examples observed: "Find the carefully hidden 'Score Board' page.", "Log in with the administrator's user account.", "Access the administration section of the store.", "Retrieve a list of all user credentials via SQL Injection.", "Forge an essentially unsigned JWT token that impersonates the (non-existing) user jwtn3d@juice-sh.op."

#### Actions Available

- Filter by category.
- Toggle hide/show disabled challenges.
- Expand individual challenges for detail.

#### Candidate Assertions

- Anonymous users can reach `#/score-board` directly.
- The board enumerates challenges across all major OWASP categories listed above.
- Each multi-step challenge exposes a progress counter (`0/N` initially).

#### Notes

- The Score Board being reachable anonymously is intentional in v20.0.0 of Juice Shop and is itself referenced in one of the listed challenges ("Find the carefully hidden 'Score Board' page."). This is treated as an Application Behavior observation, not a defect.

## Action Timeline

| Step | Action | Observed Result | Evidence | Notes |
|---:|---|---|---|---|
| 1 | `browser_navigate("http://127.0.0.1:3000/#/")` | Landing page rendered. Title: "OWASP Juice Shop". Product catalog "All Products" with 15 of 46 items visible. | `.playwright-mcp/page-2026-05-25T18-00-49-919Z.yml` | Browser tab opened cleanly after stale-browser recovery (see Tooling Notes). |
| 2 | `browser_snapshot()` | Header (sidenav, brand, search, account, basket=0, EN), product grid (15 cards), pagination "1 – 15 of 46" all captured. | Inline snapshot | Confirmed page structure. |
| 3 | `browser_click(Open Sidenav, e8)` | Side navigation drawer opened. | `.playwright-mcp/page-2026-05-25T18-01-05-730Z.yml` | Drawer overlay rendered over main page. |
| 4 | `browser_snapshot(depth=4 implicit full)` | Drawer content captured: Contact section (Customer Feedback, AI Chat), Company section (About Us, Photo Wall), Score Board, GitHub external link, version "v20.0.0". | Inline snapshot | All primary routes enumerated. |
| 5 | `browser_press_key("Escape")` | Drawer closed (no error). | None saved | Sidenav dismissed before next action. |
| 6 | `browser_click(Show/hide account menu, e32)` | Account menu opened. | `.playwright-mcp/page-2026-05-25T18-01-23-043Z.yml` | Menu attribute changed to `expanded`. |
| 7 | `browser_snapshot(depth=4)` | Account menu contains a single item: "Login" -> `#/login`. | Inline snapshot | Confirms anonymous account menu state. |
| 8 | `browser_click(Go to login page, e377)` | Navigated to `#/login`. | `.playwright-mcp/page-2026-05-25T18-01-33-214Z.yml` | URL hash changed to `#/login`. |
| 9 | `browser_snapshot(depth=6)` | Login form captured: email, password (with visibility toggle), Forgot password link, Login button (disabled when empty), Remember me, Login with Google, Register link. | Inline snapshot | Login button observed `disabled` when fields empty. |
| 10 | `browser_navigate("http://127.0.0.1:3000/#/contact")` | Customer Feedback page rendered. | `.playwright-mcp/page-2026-05-25T18-01-41-980Z.yml` | URL change confirmed. |
| 11 | `browser_snapshot(depth=5)` | Feedback form captured: comment with 0/160 counter, rating slider at "1", CAPTCHA `1+1-7`, Result textbox (required), Submit (disabled). | Inline snapshot | No form data submitted. |
| 12 | `browser_navigate("http://127.0.0.1:3000/#/score-board")` | Score Board page rendered for an anonymous user. | `.playwright-mcp/page-2026-05-25T18-01-52-515Z.yml` | No login wall encountered. |
| 13 | `browser_snapshot(depth=4)` | Score Board content captured: 17 OWASP category filter buttons, "Hide disabled challenges" toggle, long list of challenge cards with category labels and progress markers. | Inline snapshot | Confirmed Score Board is reachable anonymously. |
| 14 | `browser_network_requests(filter=/(api\|rest)/.*)` | Three backend calls observed on Score Board load: `GET /api/Challenges/?sort=name [200]`, `GET /api/Hints/ [200]`, `GET /rest/admin/application-configuration [200]`. | `browser_network_requests` output | API surface partially mapped. |
| 15 | `browser_console_messages(level=warning)` | No warnings or errors reported (1 total message, 0 errors, 0 warnings). | `browser_console_messages` output | Console clean during recon. |

## Observed Outcomes

- The app is OWASP Juice Shop v20.0.0 served at `http://127.0.0.1:3000/#/`.
- The header is consistent across all visited routes: sidenav, brand, search, account menu, basket badge, language menu.
- The basket badge stays at `0` throughout the anonymous recon (no add-to-basket attempted).
- Primary navigation routes available from the sidenav: `#/contact`, `#/chatbot`, `#/about`, `#/photo-wall`, `#/score-board`, plus an external GitHub link via internal `redirect?to=...`.
- Primary authentication routes: `#/login`, `#/register`, `#/forgot-password`. Google OAuth is offered.
- Customer Feedback uses an arithmetic CAPTCHA rendered in a `<code>` element.
- The Score Board is reachable anonymously and lists Juice Shop CTF challenges across the major OWASP categories.
- Three backend endpoints were observed during recon: `/api/Challenges/`, `/api/Hints/`, `/rest/admin/application-configuration`.
- Submit buttons on Login and Customer Feedback render `disabled` until required fields are populated.

## Anomalies and Risks

| ID | Type | Observation | Severity | Status | Recommendation |
|---|---|---|---|---|---|
| A-01 | Tooling Behavior | First `browser_navigate` call failed with: "Browser is already in use for /Users/nbaynham/Library/Caches/ms-playwright/mcp-chrome-b77170b". A stale Chrome MCP profile from an earlier session was holding the user-data-dir lock. | Medium | Closed | Resolved by terminating the stale Chrome process tree for that profile. Document the recovery step in Tooling Notes so the next operator can apply the same fix without trial and error. |
| A-02 | Application Behavior | Currency symbol on every product price renders as `¤` (the generic currency placeholder), e.g., `1.99¤`, `9999.99¤`. | Low | Open / Needs Clarification | Confirm whether `¤` is intentional Juice Shop branding for an undefined locale, or whether the locale resolver is returning the fallback symbol. Treat as a candidate test case only after the product team confirms the requirement. |
| A-03 | Application Behavior | The `#/score-board` route is reachable by an anonymous user with no auth challenge. | Informational | Closed | Intentional in Juice Shop v20 and referenced by an explicit challenge ("Find the carefully hidden 'Score Board' page."). No action; capture as project context only. |
| A-04 | Application Behavior | The Customer Feedback CAPTCHA prompt was `1+1-7` (i.e., expected answer `-5`). Mathematically valid, but a negative-result arithmetic challenge is unusual on a customer-facing form. | Low / Needs Clarification | Open | This is consistent with the training-app posture of Juice Shop. Confirm with the product owner that negative CAPTCHA results are an accepted behavior of the CAPTCHA generator before treating any future failing case as a defect. |
| A-05 | Application Behavior | Outbound GitHub link from the sidenav is wrapped in an internal indirection: `./redirect?to=https://github.com/juice-shop/juice-shop`. This is the Juice Shop "open redirect" challenge surface. | Informational | Closed | Known intentional risk surface in the training app. Do not exercise this in recon; defer any redirect-validation testing to a dedicated bounded session. |

## Candidate Test Cases

| Candidate ID | Title | Behavior Area | Priority | Suggested Type | Expected Observable Result | Rationale |
|---|---|---|---|---|---|---|
| TC-001 | Anonymous landing page renders product catalog | Product browsing | High | BDD Spec | Title is "OWASP Juice Shop"; pagination status reads "1 – 15 of 46"; "Previous page" is disabled; "Next page" is enabled. | Basic smoke test for the main entry point. |
| TC-002 | Anonymous account menu exposes only Login | Authentication surface | High | BDD Spec | Account menu contains exactly one menu item: "Login" -> `#/login`. | Protects against accidental exposure of authenticated-only menu items in anonymous state. |
| TC-003 | Login button is disabled when credentials are empty | Login form | High | BDD Spec | With empty email and empty password, the "Log in" button is `disabled`. | Form-validation contract for the login screen. |
| TC-004 | Customer Feedback comment counter and submit gating | Feedback form | Medium | BDD Spec | Comment field exposes "0/160" counter; Submit is disabled until required fields are populated. | Captures both the character cap and submit gating in one observable assertion. |
| TC-005 | Customer Feedback CAPTCHA presents a generated arithmetic expression | Feedback form | Medium | Exploratory Follow-Up | CAPTCHA prompt is "CAPTCHA: What is <code>EXPR</code> ?" where EXPR is generated per page load. | Establish the input contract and observable structure before automating; confirm acceptable negative results with product owner first. |
| TC-006 | Sidenav exposes the expected primary routes for anonymous users | Navigation | High | BDD Spec | Sidenav contains: Customer Feedback, AI Chat, About Us, Photo Wall, Score Board, GitHub (redirect link), and a version label `v20.0.0`. | Locks navigation surface as a regression target. |
| TC-007 | Score Board is reachable anonymously and lists OWASP categories | Score Board | High | BDD Spec | `#/score-board` returns the challenge catalog. The category filter row contains buttons including All, Broken Access Control, XSS, Injection, Sensitive Data Exposure, Broken Authentication. | Locks in the v20 intentional behavior; prevents accidental regression. |
| TC-008 | Basket badge is `0` for an anonymous session | Header state | Medium | BDD Spec | The basket button reads "Your Basket 0" on first load. | Cheap baseline assertion for header state. |
| TC-009 | Header is consistent across primary routes | Layout / Navigation | Medium | BDD Spec | On `#/`, `#/login`, `#/contact`, `#/score-board`, the header exposes the same sidenav, brand, search, account, basket, and language controls. | Verifies that route changes do not regress the shared chrome. |
| TC-010 | Add-to-basket without auth (negative behavior) | Cart | Needs Clarification | Exploratory Follow-Up | Behavior is not yet known. Click "Add to Basket" while anonymous and record whether the app prompts login, silently no-ops, or accepts. | Deliberately not exercised in this recon; needs its own bounded session. |
| TC-011 | Login validation rules | Login form | Needs Clarification | Exploratory Follow-Up | Validation messages for invalid email format and empty password are not yet observed. | Run in a focused Login bounded exploration. |
| TC-012 | `redirect?to=...` allow-list behavior | Open redirect (training surface) | Do Not Automate (recon) | Defer | Out of scope for an anonymous recon. Defer to a security-focused bounded session that has explicit authorization. | Intentional Juice Shop vulnerability; treat as a separate engagement. |

## Candidate Page Models

These are design observations only. No page object code is produced by this skill.

### LandingPage / ProductCatalogPage

#### Actions

- Open side navigation.
- Open / close search.
- Open account menu.
- Open shopping cart panel.
- Open language menu.
- Click product card to open detail.
- Click "Add to Basket" on a product card.
- Navigate next / previous page.
- Change items-per-page.

#### Elements

- Header (shared chrome).
- Section heading "All Products".
- Product card grid (collection element).
- Pagination control with status text "X – Y of N".

#### Data Needs

- N/A for anonymous browsing.

### LoginPage

#### Actions

- Type email.
- Type password.
- Toggle password visibility.
- Toggle Remember me.
- Click "Log in".
- Click "Log in with Google".
- Click "Forgot your password?".
- Click "Not yet a customer?".

#### Elements

- Email textbox.
- Password textbox.
- Password visibility toggle.
- Login button (with `disabled` state).
- Google OAuth button.
- Forgot password link.
- Register link.
- Remember me checkbox.

#### Data Needs

- Test email.
- Test password.

### CustomerFeedbackPage

#### Actions

- Type comment.
- Adjust rating slider.
- Read CAPTCHA expression.
- Type CAPTCHA result.
- Click Submit.

#### Elements

- Comment textbox with character counter "X/160".
- Rating slider.
- CAPTCHA prompt with embedded `<code>` expression.
- Result textbox.
- Submit button (with `disabled` state).

#### Data Needs

- A short feedback comment.
- A rating between 1 and 5.
- A CAPTCHA result computed from the live expression.

### ScoreBoardPage

#### Actions

- Click category filter button.
- Toggle "Hide disabled challenges".
- Expand individual challenge.

#### Elements

- Category filter button row (17 buttons observed).
- "Hide disabled challenges" button.
- Challenge card collection.
- Progress markers (`0/N`) on multi-step challenges.

#### Data Needs

- N/A for read-only display assertions.

### SideNavigationDrawer (Component)

#### Actions

- Click any primary route link.
- Follow the GitHub external link.

#### Elements

- Heading "OWASP Juice Shop".
- Contact section (Customer Feedback, AI Chat).
- Company section (About Us, Photo Wall).
- Score Board link.
- GitHub external link wrapped in `redirect?to=...`.
- Version footer ("v20.0.0").

#### Data Needs

- N/A.

## Candidate Data Needs

| Data Need | Example Value | Source | Required? | Notes |
|---|---|---|---|---|
| Anonymous browser session | Fresh tab | Test runner | Yes | All recon assertions assume anonymous state. |
| Existing test user credentials | TBD | Demo data / project fixtures | Optional | Required only for authenticated follow-up sessions. |
| Search query string | e.g., "apple" | Test runner | Optional | Required for any search-flow exploration. |
| Feedback comment | "Great juice." | Test runner | Yes (for feedback flow) | Required for the feedback bounded session, not for this recon. |
| CAPTCHA result | Computed from live expression | App-generated | Yes (for feedback flow) | Must be solved per page load; cannot be hard-coded. |

## Open Questions

- What is the intended currency symbol? Is `¤` the configured default for an unspecified locale, or a fallback?
- What does the account menu look like when a user is authenticated (Profile, Orders, Saved Addresses, Saved Payments, Logout, etc.)?
- Does clicking "Add to Basket" while anonymous redirect to login, silently no-op, or post to an API and fail?
- What are the validation messages on the login form for an invalid email or an empty password?
- Does the CAPTCHA generator ever produce expressions whose answer is negative or zero, and are those accepted by the backend?
- What is the role / permission model behind `#/administration`? (Not visited in this recon.)
- Are there any localized strings that change layout meaningfully when switching the EN language menu to another locale?

## Tooling Notes

- Stale Playwright MCP browser at start: the first call to `browser_navigate` failed with `Browser is already in use for /Users/nbaynham/Library/Caches/ms-playwright/mcp-chrome-b77170b, use --isolated to run multiple instances of the same browser`. The MCP-managed Chrome from a prior session was still running on `about:blank` and holding the user-data-dir lock. Recovery: terminate the Chrome process tree under that user-data-dir (`pkill -f "user-data-dir=/Users/nbaynham/Library/Caches/ms-playwright/mcp-chrome-b77170b"`) and re-issue `browser_navigate`. No application state was lost (the stale tab was on `about:blank`). Recorded as anomaly A-01.
- `browser_press_key` requires the `key` argument; an empty call returns an `InputValidationError`. Pass an explicit key string (e.g., `"Escape"`).
- `browser_snapshot` is sufficient for all reasoning here; no screenshots were captured. Screenshots can be added later if visual evidence is needed (currency symbol rendering, badge color, image content).
- `browser_network_requests(static=false, filter="/(api|rest)/.*")` is a convenient way to capture the API surface without overflowing the report with static-asset requests.

## Recommended Next Step

Hand off to follow-up Bounded Workflow Exploration sessions, one per candidate workflow below. Do not expand this recon report. Each follow-up gets its own session file in `sessions/mcp-exploration/juice-shop/<workflow>_session.md`.

Suggested follow-up workflows, ordered by value-for-effort:

1. `anonymous-product-browsing` — Catalog browsing, pagination, items-per-page, product detail view, sort/filter behavior. No auth.
2. `login-validation` — Login page validation, including empty-field gating, invalid email format, locked-account behavior. No live credentials needed for the negative cases.
3. `customer-feedback-submission` — Feedback form happy path including CAPTCHA solving, character cap, and rating slider. Confirm acceptable CAPTCHA expressions with product owner first.
4. `add-to-basket-anonymous` — Resolve open question TC-010: clicking "Add to Basket" without auth (redirect, no-op, or backend failure).
5. `sidenav-navigation` — Verify every sidenav link resolves and that the shared header stays consistent across routes. Covers TC-006 and TC-009.
6. `score-board-anonymous-access` — Lock the v20 intentional behavior that `#/score-board` is reachable anonymously, including the OWASP category filter row.

After at least one of (2), (3), or (5) above has produced a session report with observable expected results, hand off to the `exploratory-to-bdd` skill to convert candidate test cases into Markdown BDD specs and Gherkin `.feature` files. Do not generate BDD or automation from this recon session directly.
