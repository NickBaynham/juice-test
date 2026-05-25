# Quality Report — OWASP Juice Shop v20.0.0

**Date:** 2026-05-25
**Application under test:** OWASP Juice Shop v20.0.0 at `http://127.0.0.1:3000`
**Tester:** Claude Code agent, human-directed (Nick Baynham)
**Methodology:** Agentic testing pipeline — MCP-driven exploration → BDD specification → Playwright/PyTest automation
**Scope of this report:** One App Reconnaissance + three Bounded Workflow Explorations + three BDD spec sets + three automated test suites, all produced in a single conversation session.

---

## 1. Executive Summary

The current quality position of the local OWASP Juice Shop v20.0.0 instance under test is **fit for its stated purpose as a security-training application**, with **no quality findings that would block use in that role**. The same observations evaluated against the standards of a real production e-commerce application would surface a small set of accessibility, display, and chattiness issues worth addressing.

Three feature areas have been characterized end-to-end through the agentic pipeline:

- **Login validation** (14 BDD scenarios, 7 automated, all passing).
- **Anonymous product browsing** (17 BDD scenarios, 9 automated, all passing).
- **Authenticated checkout** (20 BDD scenarios, 7 automated tests covering 9 scenarios, all passing).

Total automated coverage: **23 PyTest tests, 23 passing in 46.01 seconds** against the live instance.

Several Juice Shop behaviors that would be defects in a real product are **intentional CTF training surfaces** in this app (open redirect, IDOR via order id in URL, no client-side email format validation, no password minimum length, anonymous Score Board reachability). These are clearly distinguished from real defects in Section 6 below.

The most material non-CTF findings are:

- **Accessibility (Medium / Open):** Invalid login form fields never expose `aria-invalid="true"` (L-03); collapsed payment expander leaks 32 hidden form options into the accessibility tree (C-10); two checkout Continue buttons have misleading aria-labels that name the *current* step instead of the destination (C-02, two instances).
- **Display correctness (Low / Needs Clarification):** Basket page total leaks an unrounded floating-point sum `5058.469999999999¤` (C-01); order completion line shows mixed decimal precision for the same product (C-07); order summary payment text renders `Card Holder" Bender` with a stray double-quote (C-03).
- **Performance / chattiness (Low / Open):** `/rest/user/whoami` fires 5+ times during a single checkout flow (C-08); opening a product detail dialog triggers three identical `GET /rest/products/<id>/reviews` requests (B-09).

There are **nine open product-level questions (Q1–Q9)** that block automation of a further 14 scenarios. None of the unresolved questions affects whether the automated suite passes today; they affect *which* contracts the suite is locking against future drift.

---

## 2. Scope

### 2.1 In scope

The quality assessment covers the following Juice Shop surfaces, exercised through one or more of: MCP exploratory testing, BDD specification, or automated PyTest/Playwright execution.

| Surface | Recon | Exploration | BDD | Automation |
|---|:---:|:---:|:---:|:---:|
| Landing page / product catalog | ✓ | ✓ | ✓ | ✓ |
| Product detail modal | ✓ | ✓ | ✓ | ✓ |
| Header search → search results | ✓ | ✓ | ✓ | ✓ |
| Pagination (next, previous, last, items-per-page) | — | ✓ | ✓ | ✓ |
| Inventory badges (Only N left / Sold Out) | ✓ | ✓ | ✓ (Medium) | — |
| Login form (validation surface) | ✓ | ✓ | ✓ | ✓ |
| Login auth (negative path: 401) | — | ✓ | ✓ | ✓ |
| Password visibility toggle | ✓ | ✓ | ✓ | ✓ |
| Remember-me checkbox | ✓ | ✓ | ✓ (Medium) | — |
| Side navigation drawer | ✓ | — | — | — |
| Score board | ✓ | — | — | — |
| Customer feedback form | ✓ | — | — | — |
| Basket page (`#/basket`) | — | — | ✓ | ✓ |
| Checkout: address selection | — | ✓ | ✓ | ✓ |
| Checkout: delivery method | — | ✓ | ✓ | ✓ |
| Checkout: payment selection | — | ✓ | ✓ | ✓ |
| Checkout: order summary | — | ✓ | ✓ | ✓ |
| Checkout: order placement (POST /rest/basket/N/checkout) | — | ✓ | ✓ | ✓ |
| Order completion page | — | ✓ | ✓ | ✓ |

### 2.2 Out of scope (not yet covered)

The following Juice Shop surfaces are NOT covered by any artifact in this report. They are recommended as follow-up bounded sessions; see Section 9.

- Registration (`#/register`)
- Forgot password (`#/forgot-password`)
- Google OAuth login
- Add-to-basket (anonymous AND authenticated) as a workflow
- Basket item quantity adjustment and deletion
- Product reviews (read + post)
- Track Orders (`#/track-result/...`)
- Account profile, address book, payment cards management
- Wallet top-up and wallet payment
- Coupon redemption
- Add new address / Add new card forms
- "Other payment options" expander
- Language switching (non-English locales)
- Admin section (`#/administration`)
- AI Chat (`#/chatbot`)
- About Us, Photo Wall, Privacy pages
- Tweet share intent click-through
- Print order confirmation
- Sort and filter UI (does not currently exist; this is a locked "absence of feature" assertion)
- Multi-user concurrency
- Performance under load
- Full WCAG 2.1 AA accessibility audit (axe-style sweep)
- Security audit beyond the recorded intentional CTF surfaces
- Visual regression
- Cross-browser (only Chromium has been exercised)
- Mobile / responsive
- Internationalization beyond `EN`

---

## 3. Risk Analysis

Risk is rated by likelihood × impact in two contexts: **CTF (Juice Shop's intended use)** and **Real Product (equivalent surface in a real e-commerce app)**.

| Risk | CTF context | Real-product context | Mitigation status |
|---|---|---|---|
| Accessibility: missing `aria-invalid` on invalid login fields (L-03) | Low — irrelevant to CTF challenges | **High** — WCAG 2.1 4.1.2 gap; screen readers cannot detect per-field invalid state | **Pinned** as BDD scenario LV-205 (Medium / Potential Defect). Awaiting Q3 product decision. |
| Accessibility: collapsed payment expander leaks 32 options to a11y tree (C-10) | Low | **Medium** — screen-reader users hit 32 phantom option elements | **Pinned** as CW-318 (Medium / Potential Defect). Awaiting Q7. |
| Accessibility / UX: two Continue buttons have wrong aria-labels (C-02) | Low | **Medium** — screen-reader users told the wrong destination on every checkout transition | **Pinned** as CW-305 + CW-307. Awaiting Q2. |
| Display correctness: floating-point total on basket page (C-01) | Low | **Medium** — visible to every user with > 1 item; erodes trust in totals | **Pinned** as CW-303 (`@needs-clarification`). Awaiting Q1. |
| Display correctness: stray quote in payment summary `Card Holder" Bender` (C-03) | Low | Low-to-Medium — visible on every order review | **Pinned** as CW-311. Awaiting Q3. |
| Display correctness: mixed decimal precision on order completion (C-07) | Low | Low-to-Medium — affects line totals on every order over $1000 (whole-dollar items) | **Pinned** as CW-315. Awaiting Q5. |
| Performance: chatty `whoami` calls (C-08) | Low | Medium — 5–6 calls per checkout; multiplied by traffic | **Pinned** as CW-317 (defect investigation). Awaiting Q6. |
| Performance: triple-fetch on product reviews (B-09) | Low | Low-to-Medium — 3x the necessary network on every product detail open | **Pinned** as APB-116 (Do Not Automate; defect investigation). Awaiting Q5 of anonymous-product-browsing. |
| Privacy: Tweet share intent embeds full product list (C-06) | Low — intentional in training context | **Medium** — a real customer clicking it publicly publishes their purchase | **Pinned** as CW-316 (Do Not Automate). Awaiting Q4. |
| Navigation: post-login redirect to `#/search` (C-11 + B-02) | Low | Low — UX surprise; not broken, just unexpected | **Pinned** as CW-319 and APB-113. Awaiting Q8 (cross-feature). |
| Search semantics: `apple` matches `Pineapple` (B-05) | Low — search is part of CTF surface | Low-to-Medium — search quality concern; possibly intended | **Pinned** as APB-111. Awaiting Q4. |
| State stickiness: basket page anchors on leading visible item index after page-size change (B-04) | Low | Low — defensible UX, but not what users expect | **Pinned** as APB-106. Awaiting Q3 of anonymous-product-browsing. |
| Close-search clears query (B-03) | Low | Low — UX inconsistency; "Close" should usually cancel | **Pinned** as APB-112. Awaiting Q2 of anonymous-product-browsing. |
| API naming: `/api/Quantitys`, `/api/Addresss`, `/api/Cards`, `/api/Deliverys` (B-06, C-05) | Low — irrelevant | Low — cosmetic; breaking change to rename | Recorded; no action recommended. |
| **Security: open redirect via `/redirect?to=...`** (A-05) | **Intentional CTF surface** | **Critical** — direct phishing vector | Not a defect here. **Do not export this exploration to non-CTF products.** |
| **Security: order ID exposed in URL, IDOR via `/rest/track-order/<id>`** (C-04) | **Intentional CTF surface** | **Critical** — order details readable by anyone with the URL | Not a defect here. **Do not export.** |
| **Security: no client-side email format validation, no password minimum length** (L-01, L-02) | **Intentional CTF surface** — required for SQL injection challenges | **High** — should always have format validation; password length is a baseline credential hygiene control | Pinned as LV-201 and LV-202 in a `@needs-clarification` lane. |
| **Security: anonymous user can reach Score Board (full challenge list)** (A-03) | **Intentional** — this is a CTF training app | **High** — would leak attack surface inventory in a real product | Documented only; do not export. |
| **Stock-limited test data**: "Best Juice Shop Salesman Artwork" (id 42) has stock=1; any order consumes it (Test Infrastructure risk) | High — blocks repeated test runs | N/A | **Mitigated**: automation substitutes Apple Juice (id 1) in the test fixture; documented in `automation/test_data/juice_shop_local/checkout.yaml`. The proper long-term fix is to restart Juice Shop to re-seed the DB. |
| **Tooling: stale Playwright MCP browser lock** (A-01) | N/A | N/A | **Resolved.** Recovery documented: `pkill -f "user-data-dir=…mcp-chrome-<id>"`. |
| **Tooling: mat-paginator touch-target intercepts clicks on items-per-page combobox** (B-01) | N/A | N/A | **Resolved.** Use `locator.evaluate("el => el.click()")` on `.mat-mdc-paginator-touch-target`. Documented in `LandingPage`. |
| **Tooling: Juice Shop Welcome and cookie consent banners block clicks in a fresh browser context** | N/A | N/A | **Resolved.** Helper `_seed_juice_shop_dismiss_cookies(page, base_url)` in `tests/conftest.py` seeds both `welcomebanner_status=dismiss` and `cookieconsent_status=dismiss` cookies before navigation. |

### 3.1 Top three production-context risks if Juice Shop were a real product

1. **Accessibility regression risk** (L-03, C-02, C-10). Three independent surfaces fail accessibility expectations that any e-commerce site should meet today. Concentrated in form interactions and screen-reader compatibility.
2. **Display correctness in monetary fields** (C-01, C-07). Customers see visibly wrong-looking numbers (`5058.469999999999¤`, mixed `5000¤ / 5000.00¤`). Trust erosion risk on the basket and order-completion screens.
3. **Network chattiness** (B-09, C-08). Multiple redundant API calls per user action. Performance scaling concern under real load.

None of these blocks Juice Shop's CTF training use.

---

## 4. Test Plan

### 4.1 Approach

The agentic testing pipeline used has three distinct stages, each with explicit inputs, outputs, and discipline boundaries:

```
Stage 1: mcp-exploratory-testing (skill)
         Live Playwright MCP exploration of a bounded workflow.
         Output: structured Markdown exploration session report.
         Discipline: separates observed behavior from intended behavior;
                     keeps application anomalies and tooling anomalies in
                     distinct rows; does NOT generate BDD or code.

Stage 2: exploratory-to-bdd (skill)
         Reads exploration session reports.
         Output: Markdown BDD spec, Gherkin .feature file, traceability
                 matrix, automation candidate review, BDD quality review.
         Discipline: does NOT generate Playwright code; surfaces open
                     questions and potential defects rather than guessing.

Stage 3: agentic-playwright-automation (skill)
         Reads BDD specs and automation candidate reviews.
         Output: Python Playwright/PyTest tests, page objects, components,
                 fixtures, test data, implementation reports.
         Discipline: implements only High-priority, @automatable, non-
                     @needs-clarification scenarios; never weakens
                     assertions to make tests pass; classifies failures
                     before fixing.
```

### 4.2 Coverage strategy

- **Recon first** to map the surface. Done.
- **Bounded workflow explorations** one feature at a time. Three completed (anonymous-product-browsing, login-validation, checkout-workflow); 11+ remain on the recommendation list.
- **BDD before code.** Every scenario locked in a Markdown spec + Gherkin file before any test is written.
- **Lock-current-behavior policy** for `@needs-clarification` scenarios. Tests that pin observed behavior carry an `@needs-clarification` tag so a product-owner decision to change the behavior flips the test rather than breaks confidence.
- **No assertion weakening** to make tests pass. Six failures during this conversion were all root-caused and fixed at the framework or locator layer; documented in the per-suite implementation reports.

### 4.3 Test data strategy

- **Bender** (`bender@juice-sh.op` / `OhG0dPlease1nsertLiquor!`) is the canonical authenticated test user. Publicly documented in Juice Shop's `users.yml`.
- **Synthetic unregistered credentials** (`tester@example.com` / `a`) used for negative-path login.
- **Seed-coupled values** (product names, prices, counts, totals) are extracted into `automation/test_data/juice_shop_local/*.yaml` fixtures.
- **API-based basket reseed** runs once per pytest session via `juice_shop_bender_basket_reseeded` fixture. It logs in via `/rest/user/login`, DELETEs existing basket items, then POSTs the expected items. This makes the suite self-sufficient against bender's state mutations.

### 4.4 Test environments

| Environment | Purpose | Status |
|---|---|---|
| `juice_shop_local` | Local Juice Shop instance on `http://127.0.0.1:3000` | Active. Used for all explorations and automated runs. |
| `local` (SauceDemo) | Existing SauceDemo framework, untouched | Co-resident; Juice Shop additions do not affect it. |
| `dev`, `qa` | Future remote environments | Skeleton present in `environments.yaml`; not used by Juice Shop work. |

### 4.5 Tools

- **Claude Code** (CLI) — primary driver.
- **Playwright MCP** (`@playwright/mcp` latest) — browser automation for live exploration.
- **Python 3.12 + PyTest 8.3.4 + Playwright 0.6.2 + PDM** — automated test runtime.
- **PyTest plugins:** `pytest-playwright`, `pytest-html`, `pytest-xdist`, `pytest-base-url`, `pytest-metadata`.
- **Linting:** `ruff` (configured in framework; not run as part of this assessment).
- **Reporting:** PyTest HTML report at `automation/reports/html/report.html`; JUnit XML at `automation/reports/junit/results.xml`.

---

## 5. Test Cases

### 5.1 Summary by feature

| Feature | Total scenarios in BDD spec | High priority | Implemented | Skipped (with reason) |
|---|:---:|:---:|:---:|:---:|
| Login validation | 14 | 8 | 7 (6 functions, 1 parametrized into 2) | 7 |
| Anonymous product browsing | 17 | 9 | 9 | 8 |
| Checkout workflow | 20 | 9 | 7 functions (CW-312+313+314 combined) | 11 |
| **Total** | **51** | **26** | **23 tests** | **26** |

### 5.2 Implemented automated test cases

#### Login validation (`automation/tests/ui/juice_shop/test_login_validation.py`)

| Scenario | Test | Tags |
|---|---|---|
| LV-204 | `test_lv_204_initial_state_is_empty_and_not_submittable` | `@ui @smoke @login` |
| LV-203 (Outline, email) | `test_lv_203_required_field_error_appears_after_blur[email]` | `@ui @negative @login` |
| LV-203 (Outline, password) | `test_lv_203_required_field_error_appears_after_blur[password]` | `@ui @negative @login` |
| LV-208 | `test_lv_208_failed_login_shows_generic_error` | `@ui @negative @login` |
| LV-209 | `test_lv_209_failed_login_keeps_user_on_login_page` | `@ui @negative @login` |
| LV-210 | `test_lv_210_failed_login_posts_to_auth_endpoint_once_with_401` | `@ui @api @negative @login` |
| LV-211 | `test_lv_211_password_visibility_toggle_flips_input_type_and_label` | `@ui @login` |

#### Anonymous product browsing (`automation/tests/ui/juice_shop/test_anonymous_product_browsing.py`)

| Scenario | Test | Tags |
|---|---|---|
| APB-101 | `test_apb_101_anonymous_catalog_initial_state` | `@ui @smoke` |
| APB-102 | `test_apb_102_next_page_advances_paginator_and_content` | `@ui` |
| APB-103 | `test_apb_103_last_page_disables_next_and_shows_remainder` | `@ui` |
| APB-104 | `test_apb_104_previous_page_reverses_the_paginator` | `@ui` |
| APB-105 | `test_apb_105_items_per_page_options_are_15_30_45_60` | `@ui` |
| APB-107 | `test_apb_107_product_card_click_opens_modal_not_route` | `@ui` |
| APB-108 | `test_apb_108_product_detail_dialog_content_for_known_product` | `@ui` |
| APB-109 | `test_apb_109_closing_the_product_detail_dialog` | `@ui` |
| APB-110 | `test_apb_110_header_search_routes_and_renders_results` | `@ui` |

#### Checkout workflow (`automation/tests/ui/juice_shop/test_checkout_workflow.py`)

| Scenario(s) | Test | Tags |
|---|---|---|
| CW-301 | `test_cw_301_successful_login_redirects_and_basket_badge` | `@ui @smoke @login @checkout` |
| CW-302 | `test_cw_302_basket_page_route_owner_heading_and_contents` | `@ui @checkout` |
| CW-304 | `test_cw_304_address_selection_enables_continue` | `@ui @checkout` |
| CW-306 | `test_cw_306_delivery_options_expose_three_speeds` | `@ui @checkout` |
| CW-308 | `test_cw_308_payment_screen_exposes_card_wallet_and_expanders` | `@ui @checkout` |
| CW-310 | `test_cw_310_order_summary_review_screen_contents` | `@ui @checkout` |
| **CW-312 + CW-313 + CW-314** | `test_cw_312_313_314_place_order_and_completion_state` | `@ui @api @checkout` |

### 5.3 Scenarios specified but deliberately not automated

26 scenarios across the three specs are deliberately not automated. Categories:

- **`@needs-clarification`** (14): blocked on one of Q1–Q9. Lock-current-behavior automation would risk locking a behavior the product owner intends to change.
- **Medium priority** (8): outside the High-priority skill criteria; recommended for a future Medium-priority pass.
- **`Do Not Automate`** (4): defect investigations pending Q5 / Q6, plus the intentional Juice Shop CTF IDOR scenario (CW-320) that should not be exported to non-CTF products.

Full list in each spec's automation candidate review:

- `specs/bdd/automation/login_validation_automation_candidates.md`
- `specs/bdd/automation/anonymous_product_browsing_automation_candidates.md`
- `specs/bdd/automation/checkout_workflow_automation_candidates.md`

---

## 6. Defects and Anomalies Found

All findings are classified by **type** (Application vs Tooling vs Test Data), **severity in the CTF context** vs **severity in a real-product context**, and **status**.

### 6.1 Real-product defects (would block release in a real e-commerce app)

#### Medium severity

| ID | Source | Description | Status | Tied to |
|---|---|---|---|---|
| L-03 | login-validation | Invalid login fields carry the Angular `ng-invalid` class but never receive `aria-invalid="true"`. Real WCAG 2.1 4.1.2 gap; assistive tech cannot detect the per-field invalid state. | Open / Needs Clarification (Q3) | Scenario LV-205 |
| C-02 (×2) | checkout-workflow | Two checkout Continue buttons have aria-labels that name the *current* step instead of the destination. Address page button says "Proceed to payment selection" but navigates to delivery; delivery page button says "Proceed to delivery method selection" but navigates to payment. Screen-reader users are told the wrong destination on every checkout transition. | Open / Needs Clarification (Q2) | Scenarios CW-305, CW-307 |
| C-10 | checkout-workflow | Collapsed "Add new card" expander leaks 32 month/year option elements into the accessibility tree even when no card-entry form is visible. | Open / Needs Clarification (Q7) | Scenario CW-318 |

#### Low severity

| ID | Source | Description | Status | Tied to |
|---|---|---|---|---|
| C-01 | checkout-workflow | Basket page total renders `5058.469999999999¤` (unrounded JS floating-point sum). Other views render `5058.47¤`. | Open / Needs Clarification (Q1) | Scenario CW-303 |
| C-03 | checkout-workflow | Order summary payment text renders `Card Holder" Bender` with a stray double-quote. | Open / Needs Clarification (Q3) | Scenario CW-311 |
| C-07 | checkout-workflow | Order completion line table shows `5000¤` for unit price but `5000.00¤` for the line total of the same item. Inconsistent decimal precision. | Open / Needs Clarification (Q5) | Scenario CW-315 |
| C-08 | checkout-workflow | `/rest/user/whoami` is called five or more times during a single checkout flow. Likely SPA subscription churn. | Open / Needs Clarification (Q6) | Scenario CW-317 |
| B-09 | anonymous-product-browsing | Opening a product detail dialog triggers exactly three identical `GET /rest/products/<id>/reviews` requests in a row. | Open / Needs Clarification | Scenario APB-116 |
| L-04 | login-validation | Email input is `<input type="text">`, not `<input type="email">`. Mobile keyboards will not show the email-optimized layout. | Open / Needs Clarification | Scenario LV-206 |
| L-05 | login-validation | A failed login emits a `Failed to load resource: ... 401 (Unauthorized)` line in the browser console alongside the user-facing `<mat-error>`. Pure console noise. | Open / Needs Clarification | Scenario LV-207 |
| B-02 / C-11 | browsing + checkout | Both the brand "Back to homepage" button and the post-login redirect land on `#/search` (no query) rather than `#/`. Cross-feature inconsistency. | Open / Needs Clarification (Q8) | Scenarios APB-113, CW-319 |
| B-03 | anonymous-product-browsing | Header "Close search" button collapses the input UI but preserves the active query, URL, and result set. A user clicking the close icon may reasonably expect search to be cleared. | Open / Needs Clarification (Q2 of APB) | Scenario APB-112 |
| B-04 | anonymous-product-browsing | Items-per-page change preserves the leading visible item index rather than the page index. Going from page 3 of size 15 to size 30 lands on page 2 of size 30, not page 1. | Open / Needs Clarification | Scenario APB-106 |
| B-05 | anonymous-product-browsing | Search applies substring matching to product names. Query `apple` returns "Apple Juice", "Apple Pomace", AND "Pineapple Juice". | Open / Needs Clarification (Q4) | Scenario APB-111 |
| B-06, C-05 | browsing + checkout | API endpoint names are mis-pluralized: `/api/Addresss` (three s), `/api/Deliverys`, `/api/Cards`, `/api/Quantitys`. | Open (cosmetic) | Not pinned |
| C-06 | checkout-workflow | Tweet share intent on order completion page embeds the full per-order product list as URL-encoded text. Privacy implication for a real shop. | Open / Needs Clarification (Q4) | Scenario CW-316 |
| PD-OBS-1 | login_validation automation | Login form has two distinct error surfaces (`<mat-error>` for blur, `<div class="error">` for server rejection). The predecessor session report conflated them. | Closed (corrected in automation; spec recommendation pending) | Documented in `automation/reports/automation/login_validation_suite_implementation_report.md` |
| PD-OBS-2 | checkout_workflow automation | Post-order basket badge persists with text `"0"` instead of being removed when the basket is empty. | Documented; not blocking | `automation/reports/automation/checkout_workflow_suite_implementation_report.md` |

#### Cosmetic / informational

| ID | Source | Description | Status |
|---|---|---|---|
| A-02 | recon | Product prices render with currency placeholder `¤` rather than a real currency symbol (e.g., `$`, `€`). | Open / Needs Clarification |
| A-04 | recon | Customer Feedback CAPTCHA prompt at session time was `1+1-7` (expected `-5`). Negative-result CAPTCHAs are unusual on a customer-facing form. | Open / Needs Clarification |

### 6.2 Intentional CTF training surfaces (NOT defects in this product)

The following findings are part of Juice Shop's deliberate vulnerability surface. They are observable and look like defects, but **all should be left alone** in this app. They are documented to make the surface visible and to prevent accidental export to non-CTF products.

| ID | Description | Real-product severity |
|---|---|---|
| A-03 | Score Board route `#/score-board` is reachable by anonymous users. Reveals the full attack-surface inventory. | Would be High in a real product. |
| A-05 | Sidenav GitHub link is wrapped in an `./redirect?to=https://github.com/...` indirection — Juice Shop's "open redirect" surface. | Would be Critical in a real product. |
| C-04 | Order ID is exposed in the URL path (`#/order-completion/<id>`); `/rest/track-order/<id>` is reachable without an ownership re-check. | IDOR — would be Critical in a real product. |
| L-01 | No client-side email format validation. Form accepts any non-empty string including `@`, `notanemail`. | Would be High in a real product. |
| L-02 | No client-side password minimum length. Single character `a` accepted. | Would be High in a real product. |
| C-09 | Persistent "Login Bender" CTF challenge banner crowds the layout on every authenticated page until manually dismissed. | N/A in a real product. |

### 6.3 Tooling anomalies (resolved during this engagement)

| ID | Description | Resolution |
|---|---|---|
| A-01 | First MCP `browser_navigate` call failed with "Browser is already in use" — stale Chromium process holding the user-data-dir lock. | `pkill -f "user-data-dir=…mcp-chrome-<id>"` and retry. Documented in app_reconnaissance_session.md Tooling Notes. |
| B-01 | Material `mat-mdc-paginator-touch-target` overlay intercepts pointer events on the items-per-page combobox. | Click the touch-target div via `locator.evaluate("el => el.click()")`. Encapsulated in `LandingPage.open_items_per_page_menu()`. |
| (Welcome banners) | Juice Shop's Welcome and cookie-consent banners block clicks in any fresh browser context. The MCP browser had cached dismissals; pytest-playwright contexts do not. | Helper `_seed_juice_shop_dismiss_cookies(page, base_url)` in `tests/conftest.py` seeds both cookies on the context before navigation. |
| L-06 | User-supplied target URL contained a duplicated protocol (`http://http://...`). | Normalized silently and proceeded. Recorded as a recommendation: skill should warn rather than silently normalize. |
| (mat-table vs table) | Three distinct table-rendering patterns in Juice Shop (Material web component `<mat-table>` → `<mat-row>`; standard HTML `<table class="mat-table">` → `<tr class="mat-row">`; nested `<mat-card>` containers). | Page-object locators updated per page after empirical inspection. Documented in `checkout_workflow_suite_implementation_report.md`. |

### 6.4 Test data anomalies (resolved during this engagement)

| ID | Description | Resolution |
|---|---|---|
| (Salesman Artwork) | Product id 42 ("Best Juice Shop Salesman Artwork") has stock=1. Any order consumes the single unit, after which the API rejects further add-to-basket requests with `{"error":"We are out of stock! Sorry for the inconvenience."}`. | Substituted Apple Juice (id 1) in `automation/test_data/juice_shop_local/checkout.yaml`. Recomputed totals from `5058.47¤` to `60.46¤`. The proper long-term fix is to restart Juice Shop to re-seed the DB. |

---

## 7. Test Results

### 7.1 Latest full run

```
$ cd automation && APP_ENV=local pdm run pytest tests/ui/juice_shop/ -v

tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_101_anonymous_catalog_initial_state[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_102_next_page_advances_paginator_and_content[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_103_last_page_disables_next_and_shows_remainder[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_104_previous_page_reverses_the_paginator[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_105_items_per_page_options_are_15_30_45_60[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_107_product_card_click_opens_modal_not_route[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_108_product_detail_dialog_content_for_known_product[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_109_closing_the_product_detail_dialog[chromium] PASSED
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_110_header_search_routes_and_renders_results[chromium] PASSED
tests/ui/juice_shop/test_checkout_workflow.py::test_cw_301_successful_login_redirects_and_basket_badge[chromium] PASSED
tests/ui/juice_shop/test_checkout_workflow.py::test_cw_302_basket_page_route_owner_heading_and_contents[chromium] PASSED
tests/ui/juice_shop/test_checkout_workflow.py::test_cw_304_address_selection_enables_continue[chromium] PASSED
tests/ui/juice_shop/test_checkout_workflow.py::test_cw_306_delivery_options_expose_three_speeds[chromium] PASSED
tests/ui/juice_shop/test_checkout_workflow.py::test_cw_308_payment_screen_exposes_card_wallet_and_expanders[chromium] PASSED
tests/ui/juice_shop/test_checkout_workflow.py::test_cw_310_order_summary_review_screen_contents[chromium] PASSED
tests/ui/juice_shop/test_checkout_workflow.py::test_cw_312_313_314_place_order_and_completion_state[chromium] PASSED
tests/ui/juice_shop/test_login_validation.py::test_lv_204_initial_state_is_empty_and_not_submittable[chromium] PASSED
tests/ui/juice_shop/test_login_validation.py::test_lv_203_required_field_error_appears_after_blur[chromium-email] PASSED
tests/ui/juice_shop/test_login_validation.py::test_lv_203_required_field_error_appears_after_blur[chromium-password] PASSED
tests/ui/juice_shop/test_login_validation.py::test_lv_208_failed_login_shows_generic_error[chromium] PASSED
tests/ui/juice_shop/test_login_validation.py::test_lv_209_failed_login_keeps_user_on_login_page[chromium] PASSED
tests/ui/juice_shop/test_login_validation.py::test_lv_210_failed_login_posts_to_auth_endpoint_once_with_401[chromium] PASSED
tests/ui/juice_shop/test_login_validation.py::test_lv_211_password_visibility_toggle_flips_input_type_and_label[chromium] PASSED

============================= 23 passed in 46.01s ==============================
```

### 7.2 Per-suite breakdown

| Suite | Tests | Passing | Failing | Runtime |
|---|:---:|:---:|:---:|:---:|
| `test_login_validation.py` | 7 | 7 | 0 | 6.11s (isolated) |
| `test_anonymous_product_browsing.py` | 9 | 9 | 0 | 9.32s (isolated) |
| `test_checkout_workflow.py` | 7 | 7 | 0 | 36.18s (isolated) |
| **Combined** | **23** | **23** | **0** | **46.01s** |

### 7.3 First-pass-vs-final-pass

| Suite | Tests passing on first run | Tests passing after framework iterations | Iterations required |
|---|:---:|:---:|:---:|
| Login validation | 5/7 | 7/7 | 2 (welcome-banner cookie seed; server-error locator) |
| Anonymous product browsing | 6/9 (within `-k` filter) | 9/9 | 3 (touch-target auto-wait; catalog-loaded wait; `to_have_url` regex) |
| Checkout workflow | 0/2 (CW-301, CW-302) | 7/7 | 6 (mat-row vs table; fa-layers-counter vs mat-badge; API reseed; Salesman Artwork substitute; nested mat-card disambiguation; order-id URL regex) |

All iterations were resolved at the framework / locator / test-data layer per the skill's failure classification policy. **No test was made to pass by weakening an assertion.**

### 7.4 State mutation during a run

The combined `test_cw_312_313_314_place_order_and_completion_state` test is the **only state-mutating test** in the suite. It places exactly one real order on bender's account per pytest session. The session-scoped `juice_shop_bender_basket_reseeded` fixture re-seeds bender's basket at the start of each session via the Juice Shop REST API, so the suite is self-sufficient across repeated runs.

After a full suite run, bender will have one additional order in his order history compared to the previous run, and his basket will be empty until the next session's reseed.

### 7.5 Reports

- HTML: `automation/reports/html/report.html`
- JUnit XML: `automation/reports/junit/results.xml`
- Per-suite implementation reports:
  - `automation/reports/automation/login_validation_suite_implementation_report.md`
  - `automation/reports/automation/anonymous_product_browsing_suite_implementation_report.md`
  - `automation/reports/automation/checkout_workflow_suite_implementation_report.md`

---

## 8. Open Questions (Q1–Q9)

Decisions on the following nine questions would unlock automation of 14 additional scenarios (the `@needs-clarification` lane) and let several others graduate from "lock current behavior" to "verify intended behavior".

| # | Question | Blocks scenarios | Decision owner | Severity if left open |
|---|---|---|---|:---:|
| Q1 | Should the basket-page total be rounded to 2 decimals like every other view? | CW-303 | Product | Low |
| Q2 | Should the two checkout Continue buttons' aria-labels name the next step instead of the current step? | CW-305, CW-307 | Product / Accessibility | Medium |
| Q3 | Should invalid form fields receive `aria-invalid="true"` for assistive tech? Should the `Card Holder" Bender` stray quote be fixed? | LV-205, CW-311 | Accessibility / Engineering | Medium |
| Q4 | Should the Tweet share intent on order completion strip per-product detail? Is substring search the intended matching strategy? | CW-316, APB-111 | Product / Privacy | Low-to-Medium |
| Q5 | Should unit prices on the order-completion line table use 2-decimal precision consistently? Are the three identical `GET /rest/products/<id>/reviews` calls on dialog open intentional? | CW-315, APB-116 | Engineering | Low |
| Q6 | What is the intended `whoami` call budget per checkout flow? | CW-317 | Engineering / Performance | Medium |
| Q7 | Should the collapsed Add-new-card expander hide its option elements from the accessibility tree? | CW-318 | Accessibility | Medium |
| Q8 | Should the post-login redirect and the brand "Back to homepage" button both land on `#/` instead of `#/search`? | CW-319, APB-113 | Product | Low |
| Q9 | Are the decimal-rendering inconsistencies (C-01, C-07) symptoms of a missing project-wide currency formatter? | CW-303, CW-315 (and any future monetary display scenario) | Engineering | Medium — cascades |

Suggested ordering: **Q9 first** (cascades into Q1 and Q5), then **Q2 + Q3 + Q7** together (the accessibility cluster), then **Q8** (cross-feature navigation), then Q4/Q5/Q6 as time allows.

---

## 9. Recommendations

### 9.1 For Juice Shop (the application)

Treat this list as the queue of small product-owner decisions and engineering fixes that would address the real-product findings without affecting the CTF posture.

1. **Decide the accessibility cluster (Q2, Q3, Q7) first.** Three independent surfaces fail accessibility expectations that are baseline for any e-commerce site today. None of them are part of the CTF challenge surface, so fixing them does not affect Juice Shop's training value.
2. **Introduce a project-wide currency formatter (Q9, Q1, Q5).** The basket page floating-point leak (`5058.469999999999¤`) and the order-completion mixed-precision issue both have the same root cause: ad-hoc string interpolation of `Number` values. A single `formatCurrency()` helper applied at the display layer fixes both.
3. **Decide the navigation consistency question (Q8).** Two unrelated surfaces (post-login redirect, brand button) both land on `#/search` instead of `#/`. Pick one and standardize.
4. **Fix the stray quote in the order summary payment text (C-03).** One-character fix in the relevant string template; fully cosmetic but visible on every order review.
5. **Cache `/rest/user/whoami` per session (C-08).** A single root-level effect in the SPA would eliminate the 5+ redundant calls per checkout.
6. **Investigate the triple-fetch on `/rest/products/<id>/reviews` (B-09).** Likely an Angular subscription churn; one component subscribes more than once.
7. **Restart and re-seed the local Juice Shop instance.** The current instance has bender's Salesman Artwork (id 42) consumed, which is the root cause of the test data substitution in `checkout.yaml`. After re-seeding, the automation can be re-baselined to assert the original spec values.

### 9.2 For the testing pipeline (the agentic methodology)

8. **Add an `@needs-clarification` automation lane.** Once Q1–Q9 begin landing, the 14 `@needs-clarification` scenarios across the three specs can be automated and run as a separate suite. Failures in that lane signal a product-owner decision flip rather than a real regression — which a separate suite makes obvious.
9. **Implement an axe-style accessibility sweep.** Three of the highest-impact production-context findings (L-03, C-02, C-10) are accessibility issues. A scheduled axe sweep across all routes would catch the next one before it ships.
10. **Add visual regression for the basket and order completion screens.** Display correctness issues (C-01, C-07, C-03) are visible to every user and easy to spot in screenshots; a pixel-diff at known points in the flow would catch the next one even before locators know to look.
11. **Expand the bounded-session backlog.** The 11+ recommended follow-up sessions in Section 2.2 cover the remaining product surface area; pick at the cadence the product-owner-decision throughput supports. Highest-value next sessions: registration, add-to-basket-authenticated, forgot-password, wallet-top-up.

### 9.3 For the automation framework

12. **JWT injection optimization.** The checkout suite spends ~7s on per-test UI logins. Switching the `juice_shop_authenticated_page` fixture to inject a JWT cookie + localStorage entry would cut suite runtime by ~25%. Defer until suite size makes it worth it.
13. **Cross-browser run.** All Juice Shop tests have been exercised against Chromium only. Adding Firefox and WebKit (both already supported by pytest-playwright) would catch browser-specific locator surprises.
14. **CI scaffolding.** GitHub Actions workflow file is not yet present. Adding one with: pull request → install + lint + unit + smoke + a11y; nightly → full suite + linkcheck — would make this work continuously visible without manual invocation.
15. **Document the test data substitution.** `checkout.yaml` already has a comment block explaining the Salesman Artwork → Apple Juice substitution. When Juice Shop is re-seeded, revert the substitution and document the rationale in `automation/reports/automation/checkout_workflow_suite_implementation_report.md`.
16. **Establish a "needs-reseed" detection check in CI.** A small pre-test helper that calls `GET /rest/basket/3` after API login and warns if the basket is in an unexpected state would surface seed drift early.

### 9.4 For the next product iteration

17. **Treat the BDD spec quality reviews as the source of truth for product clarifications.** Each spec's `specs/bdd/reviews/*_bdd_quality_review.md` ends with an Approval Recommendation and a concrete list of revisions. Walking that list with the product owner is the highest-leverage activity for the next iteration.
18. **Run a `claude-code-setup:claude-automation-recommender` pass on this repo** if the testing pipeline is going to scale to more features or other apps. The recurring patterns (welcome-banner seeding, API-based reseed, locator strategy choices) are good candidates for project-level hooks or shared utilities.

---

## 10. Artifact Index

### Source artifacts (input to this report)

- `sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md` (468 lines)
- `sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md` (372 lines)
- `sessions/mcp-exploration/juice-shop/login-validation_session.md` (258 lines)
- `sessions/mcp-exploration/juice-shop/checkout-workflow_session.md` (508 lines)

### BDD spec sets

- Login validation: `specs/bdd/markdown/login_validation.md`, `specs/bdd/features/login_validation.feature`, plus traceability, automation, and review files in their respective subdirectories.
- Anonymous product browsing: `specs/bdd/markdown/anonymous_product_browsing.md`, `specs/bdd/features/anonymous_product_browsing.feature`, plus subdirectory files.
- Checkout workflow: `specs/bdd/markdown/checkout_workflow.md`, `specs/bdd/features/checkout_workflow.feature`, plus subdirectory files.

### Automation

- Framework: `automation/framework/pages/juice_shop/` (login, landing, product_detail_dialog, basket, address_select, delivery_method, payment_select, order_summary, order_completion); `automation/framework/components/juice_shop/header_search.py`; `automation/framework/models/login_credential.py`.
- Tests: `automation/tests/ui/juice_shop/` (login_validation, anonymous_product_browsing, checkout_workflow).
- Test data: `automation/test_data/juice_shop_local/` (login.yaml, catalog.yaml, checkout.yaml).
- Fixtures: `automation/tests/conftest.py` (Juice Shop section).
- Implementation reports: `automation/reports/automation/login_validation_suite_implementation_report.md`, `anonymous_product_browsing_suite_implementation_report.md`, `checkout_workflow_suite_implementation_report.md`.

### Blog post

- `blogs/skill-driven-exploratory-testing-juice-shop.md` — narrative companion to the App Reconnaissance + Anonymous Product Browsing work. Also published at `https://testingwithagents.com/blog/skill-driven-exploratory-testing-juice-shop/`.

---

**End of report.**
