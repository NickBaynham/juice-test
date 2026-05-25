# Suite Implementation Report: Anonymous Product Browsing (Juice Shop)

## Summary

Converted the High-priority, `@automatable`, non-`@needs-clarification` subset of the `anonymous_product_browsing` BDD spec into Python Playwright/PyTest automation. Nine scenarios from the spec map to nine pytest test functions, **9/9 passing** in 9.32s against the live Juice Shop v20.0.0 instance at `http://127.0.0.1:3000`.

Combined Juice Shop suite (login_validation + anonymous_product_browsing): **16/16 passing** in 12.76s.

Feature: Anonymous Product Browsing
Source BDD spec: `specs/bdd/markdown/anonymous_product_browsing.md`
Source Gherkin: `specs/bdd/features/anonymous_product_browsing.feature`
Predecessor session: `sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md`
Automation candidate review: `specs/bdd/automation/anonymous_product_browsing_automation_candidates.md`

## Scenarios Implemented

| Scenario ID | Pytest Test | Result |
|---|---|---|
| APB-101 | `test_apb_101_anonymous_catalog_initial_state` | PASSED |
| APB-102 | `test_apb_102_next_page_advances_paginator_and_content` | PASSED |
| APB-103 | `test_apb_103_last_page_disables_next_and_shows_remainder` | PASSED |
| APB-104 | `test_apb_104_previous_page_reverses_the_paginator` | PASSED |
| APB-105 | `test_apb_105_items_per_page_options_are_15_30_45_60` | PASSED |
| APB-107 | `test_apb_107_product_card_click_opens_modal_not_route` | PASSED |
| APB-108 | `test_apb_108_product_detail_dialog_content_for_known_product` | PASSED |
| APB-109 | `test_apb_109_closing_the_product_detail_dialog` | PASSED |
| APB-110 | `test_apb_110_header_search_routes_and_renders_results` | PASSED |

Reports at `automation/reports/html/report.html` and `automation/reports/junit/results.xml`.

## Scenarios Skipped (with reason)

| Scenario ID | Reason |
|---|---|
| APB-106 | Medium priority + `@needs-clarification` (Q3 — items-per-page anchor strategy). |
| APB-111 | High but `@needs-clarification` (Q4 — substring vs prefix search). |
| APB-112 | Medium priority + `@needs-clarification` (Q2 — Close-search behavior). |
| APB-113 | Medium priority + `@needs-clarification` (Q1 — brand button target). |
| APB-114 | Medium priority. |
| APB-115 | Medium priority. |
| APB-116 | `Do Not Automate` (pending Q5 — triple-fetch on reviews). |
| APB-117 | Low priority + `@needs-clarification` (Q6 — same-route catalog stickiness). |

## Files Created or Modified

### Created

- `automation/framework/pages/juice_shop/landing_page.py` — `LandingPage` for the catalog and search-results routes (`#/` and `#/search?q=...`). Exposes `main_heading`, `product_articles`, `product_card_open_button(name)`, `paginator_range_label`, `paginator_previous_button`, `paginator_next_button`, `paginator_items_per_page_trigger`, plus action methods `click_next_page`, `click_previous_page`, `is_next_page_aria_disabled`, `is_previous_page_aria_disabled`, `open_items_per_page_menu`, `items_per_page_options`, `open_product_detail(name)`. The `open()` method waits for the paginator range label to show non-zero data before returning, to avoid races against Angular's initial render.
- `automation/framework/pages/juice_shop/product_detail_dialog.py` — `ProductDetailDialog` wrapper for the `mat-dialog-container` overlay. Pure wrapper over an already-opened dialog; no navigation. Exposes `container`, `heading`, `close_button`, `reviews_button`, `contains_text(value)`, and `close()`.
- `automation/framework/components/juice_shop/__init__.py` — package marker.
- `automation/framework/components/juice_shop/header_search.py` — `HeaderSearch` component over the shared header search affordance. Exposes `open_button`, `input`, `close_button`, and `submit(query)` (which opens, types, and presses Enter).
- `automation/test_data/juice_shop_local/catalog.yaml` — anchors for `expected_total` (46), `default_page_size` (15), `items_per_page_options` (15/30/45/60), `known_product` (Apple Juice 1000ml + price + description + reviews count), `last_page_product`, and search expectations (`apple` → 3 results).
- `automation/tests/ui/juice_shop/test_anonymous_product_browsing.py` — the nine implemented tests.
- `automation/reports/automation/anonymous_product_browsing_suite_implementation_report.md` — this report.

### Modified

- `automation/tests/conftest.py` — added `juice_shop_landing_page`, `juice_shop_product_detail_dialog`, `juice_shop_header_search`, and `juice_shop_catalog_data` fixtures. Refactored the Juice Shop welcome/cookie banner seeding into a private helper `_seed_juice_shop_dismiss_cookies(page, base_url)` so both `juice_shop_login_page` and `juice_shop_landing_page` (and any future Juice Shop page fixture) reuse it without duplication.

The existing SauceDemo fixtures, page objects, tests, and the prior login_validation Juice Shop tests were not touched.

## Implementation Highlights

### Reusing the framework extension from login_validation

The shape established by the login_validation conversion carried over cleanly:

- `juice_shop_local` environment in `environments.yaml` already existed; no change needed.
- Juice Shop page objects continue to live under `framework/pages/juice_shop/`.
- The `_seed_juice_shop_dismiss_cookies` helper replaces the inline cookie code that was in the `juice_shop_login_page` fixture. New page fixtures call the helper in one line.
- New: Juice Shop components live under `framework/components/juice_shop/`.

### Locator choices

| Element | Locator | Justification |
|---|---|---|
| Product card open affordance | `section[aria-label="Click for more information about the product"]` filtered by visible card text | The affordance is a `<section role="button">`, not a `<button>`. Filtering by the product name is the only stable way to pick a specific card without depending on positional `nth-child` selectors. |
| Mat-dialog overlay | `mat-dialog-container` | The standard Material dialog container; one per open dialog. |
| Mat-dialog content | scoped to `container.locator(...)` | All content assertions are scoped to the dialog so catalog-card name collisions cannot match. |
| Paginator range label | `mat-paginator .mat-mdc-paginator-range-label` | Single label inside the paginator with the visible "S – E of N" text. |
| Paginator nav buttons | `button.mat-mdc-paginator-navigation-{previous,next}` | Stable Material class; aria-disabled (not DOM disabled) is the source of truth for state (B-08). |
| Paginator items-per-page touch-target | `mat-paginator .mat-mdc-paginator-touch-target` | The overlay that intercepts pointer events on the mat-select. Clicked via `locator.evaluate("el => el.click()")` so Playwright auto-waits for the element to exist (B-01). |
| Mat-option | `mat-option` | Listbox options rendered into the CDK overlay container after the menu opens. |
| Header search input | `input[type="text"]` (first) | The header search input has no id or aria-label; this is the smallest stable cut. |
| Header search open/close buttons | `get_by_role("button", name="Open search" | "Close search")` | Accessible names match the icon button. |

No XPath used. No `data-test` fallbacks.

## Test Results

```
$ APP_ENV=local pdm run pytest tests/ui/juice_shop/test_anonymous_product_browsing.py -v
...
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_101_anonymous_catalog_initial_state[chromium] PASSED [ 11%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_102_next_page_advances_paginator_and_content[chromium] PASSED [ 22%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_103_last_page_disables_next_and_shows_remainder[chromium] PASSED [ 33%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_104_previous_page_reverses_the_paginator[chromium] PASSED [ 44%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_105_items_per_page_options_are_15_30_45_60[chromium] PASSED [ 55%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_107_product_card_click_opens_modal_not_route[chromium] PASSED [ 66%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_108_product_detail_dialog_content_for_known_product[chromium] PASSED [ 77%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_109_closing_the_product_detail_dialog[chromium] PASSED [ 88%]
tests/ui/juice_shop/test_anonymous_product_browsing.py::test_apb_110_header_search_routes_and_renders_results[chromium] PASSED [100%]

============================== 9 passed in 9.32s ===============================
```

Combined Juice Shop suite:

```
$ APP_ENV=local pdm run pytest tests/ui/juice_shop/ -v
...
============================= 16 passed in 12.76s ==============================
```

## Iteration Log (what failed first and why)

Three correctable issues surfaced. None required weakening any assertion.

### Issue 1 — Touch-target click hit `null` (Framework Issue / Timing)

**Symptom:** APB-105 raised `Page.evaluate: TypeError: Cannot read properties of null (reading 'click')` from a bare `page.evaluate("() => document.querySelector('mat-paginator .mat-mdc-paginator-touch-target').click()")`.

**Root cause:** The bare `page.evaluate` resolves immediately and bypasses Playwright's auto-wait. When the test ran the evaluate, Angular hadn't yet rendered the paginator on the page.

**Fix:** Replaced the bare evaluate with `self._paginator_touch_target.evaluate("el => el.click()")` — a locator-scoped evaluate that auto-waits for the element to exist. The TOOL WORKAROUND comment was retained to preserve the predecessor session's tooling note (B-01).

**Classification:** Framework Issue (the framework's own helper bypassed auto-wait).

### Issue 2 — APB-103 broke on a transient `0 of 0` paginator state (Framework Issue)

**Symptom:** APB-103's bounded "click Next until disabled" loop exited on the first iteration. The assertion `Locator expected to have text '46 – 46 of 46'` then failed against actual `1 – 15 of 46`.

**Root cause:** During Angular's initial render, the paginator shows `0 of 0` and both nav buttons are aria-disabled (no data → nothing to navigate). The loop checked `is_next_page_aria_disabled()` and got `True`, so it broke immediately before any clicks happened.

**Fix:** Updated `LandingPage.open()` to wait for the paginator range label to match the regex `\d+\s+–\s+\d+\s+of\s+\d+` before returning. This forces the test to start from a stable, data-loaded state. Comment in the method body documents the why.

**Classification:** Framework Issue (the framework's `open()` method returned before the page was usable for paginator state reads).

### Issue 3 — APB-110 `to_have_url` rejected lambda (Framework Issue / API Misuse)

**Symptom:** `playwright._impl._errors.Error: value must be a string or regular expression` from `expect(page).to_have_url(lambda url: url.endswith(...))`.

**Root cause:** Playwright Python's `to_have_url` accepts only a string literal or a compiled regex pattern, not a callable (unlike JS Playwright which does support function matchers).

**Fix:** Switched to `re.compile(rf"#/search\?q={re.escape(query)}$")`. Same URL-base-decoupling intent, correct API.

**Classification:** Framework Issue (incorrect Playwright Python API usage).

## Open Questions and Potential Defects

All open questions and potential defects from the BDD spec remain unchanged. None of Q1–Q7 / PD-1–PD-7 were resolved by this automation pass — converting `@needs-clarification` scenarios is deliberately deferred.

No new product-level defects were observed during automation.

## Adherence Checklist

- [x] Source spec is referenced in every new test docstring (BDD spec path + scenario name + Scenario ID).
- [x] Tests follow Arrange / Act / Assert with top-level `expect` assertions.
- [x] No `time.sleep` and no arbitrary `wait_for_timeout` introduced.
- [x] Page objects expose locators and actions; no business assertions are hidden inside them.
- [x] Components used for the reusable header search region (`HeaderSearch`).
- [x] Fixtures named for the resource; live in `automation/tests/conftest.py`.
- [x] No hard-coded URLs, credentials, product names, or counts in tests. All literals come from `test_data/juice_shop_local/catalog.yaml`.
- [x] Test data lives under `automation/test_data/juice_shop_local/`.
- [x] Locators follow the priority order (role/name and stable Material classes); no XPath used.
- [x] Existing patterns reused (`BasePage`, the Juice Shop fixture pattern from login_validation, the cookie-seed helper that was extracted during this pass).
- [x] Implementation report written.
- [x] No Cucumber/Behave artifacts introduced.
- [x] No secrets committed (no credentials used in this anonymous-only feature).
- [x] No automatic commits, pushes, or pull requests performed.

## Recommended Next Steps

1. **`@needs-clarification` lane.** When Q1 (brand button target), Q2 (Close-search semantics), Q3 (items-per-page anchor), Q4 (substring vs prefix search), and Q6 (catalog stickiness) land, add APB-106, APB-111, APB-112, APB-113, APB-117 to the suite. They should run with a `@needs_clarification` pytest marker so a Q-flip cannot break the main lane.

2. **Medium-priority pass.** APB-114 (no sort/filter UI), APB-115 (inventory badges) are Ready but Medium — a useful nightly regression layer once the High-priority smoke is stable.

3. **Seed fixture.** The catalog data file (`test_data/juice_shop_local/catalog.yaml`) is the single canonical place for seed-coupled values. If/when the Juice Shop seed changes, every assertion in this suite that uses a literal price, product name, count, or search-result list will surface as a fixture mismatch. Consider adding a CI guard that diffs the fixture against a `GET /api/Products` snapshot.

4. **Checkout next.** The `checkout_workflow` BDD spec is the largest remaining (12 High + Ready scenarios) but requires authentication, basket setup, and an environment-reset strategy for CW-312 (which actually places an order). Decide per-run re-seed vs rolling test account before starting that conversion.
