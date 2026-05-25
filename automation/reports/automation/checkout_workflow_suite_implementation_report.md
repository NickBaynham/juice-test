# Suite Implementation Report: Checkout Workflow (Juice Shop)

## Summary

Converted the High-priority, `@automatable`, non-`@needs-clarification` subset of the `checkout_workflow` BDD spec into Python Playwright/PyTest automation. Nine source scenarios from the spec map to seven pytest test functions (CW-312, CW-313, CW-314 are combined into one test that places exactly one order per run — see "Combined test rationale" below). **7/7 passing** in 36.18s against the live Juice Shop v20.0.0 instance at `http://127.0.0.1:3000`.

Combined Juice Shop suite (login + browsing + checkout): **23/23 passing** in 46.01s.

Feature: Checkout Workflow
Source BDD spec: `specs/bdd/markdown/checkout_workflow.md`
Source Gherkin: `specs/bdd/features/checkout_workflow.feature`
Predecessor session: `sessions/mcp-exploration/juice-shop/checkout-workflow_session.md`
Automation candidate review: `specs/bdd/automation/checkout_workflow_automation_candidates.md`

## Scenarios Implemented

| Scenario ID | Pytest Test | Result |
|---|---|---|
| CW-301 | `test_cw_301_successful_login_redirects_and_basket_badge` | PASSED |
| CW-302 | `test_cw_302_basket_page_route_owner_heading_and_contents` | PASSED |
| CW-304 | `test_cw_304_address_selection_enables_continue` | PASSED |
| CW-306 | `test_cw_306_delivery_options_expose_three_speeds` | PASSED |
| CW-308 | `test_cw_308_payment_screen_exposes_card_wallet_and_expanders` | PASSED |
| CW-310 | `test_cw_310_order_summary_review_screen_contents` | PASSED |
| CW-312 + CW-313 + CW-314 | `test_cw_312_313_314_place_order_and_completion_state` | PASSED |

Combined test rationale (CW-312 + 313 + 314): All three scenarios observe the SAME post-place-order state transition. Splitting them into three pytest tests would either (a) place three orders per run (accumulating state), or (b) require sharing the server-generated order-id across function-scoped contexts (fragile). The combined test's docstring lists all three source scenario IDs and each assertion block is labelled. The skill's "one behavior per test" rule is interpreted here as one behavior = one state transition, not one assertion.

## Scenarios Skipped (with reason)

| Scenario ID | Reason |
|---|---|
| CW-303 | High but `@needs-clarification` (Q1 — basket floating-point total). |
| CW-305 | Medium + `@potential-defect` (Q2 — address Continue aria-label). |
| CW-307 | Medium + `@potential-defect` (Q2 — delivery Continue aria-label). |
| CW-309 | Medium priority. |
| CW-311 | Medium + `@potential-defect` (Q3 — stray quote in payment summary). |
| CW-315 | Medium + `@potential-defect` (Q5 — mixed decimal precision). |
| CW-316 | `Do Not Automate` (Q4 — Tweet share intent privacy). |
| CW-317 | `Do Not Automate` (Q6 — whoami chattiness). |
| CW-318 | Medium + `@potential-defect` (Q7 — collapsed expander a11y leak). |
| CW-319 | Medium + `@needs-clarification` (Q8 — post-login redirect target). |
| CW-320 | `Do Not Automate` (intentional CTF IDOR surface; do not export). |

## Files Created or Modified

### Created

- `automation/framework/pages/juice_shop/basket_page.py` — `BasketPage` for `#/basket`. Exposes `heading`, `basket_rows`, `basket_badge`, `checkout_button`.
- `automation/framework/pages/juice_shop/address_select_page.py` — `AddressSelectPage` for `#/address/select`. Exposes `heading`, `address_radios`, `continue_button`, `select_first_address()`.
- `automation/framework/pages/juice_shop/delivery_method_page.py` — `DeliveryMethodPage` for `#/delivery-method`. Exposes `heading`, `delivery_option_rows`, `continue_button`, `select_delivery_option(label)`.
- `automation/framework/pages/juice_shop/payment_select_page.py` — `PaymentSelectPage` for `#/payment/shop`. Exposes `heading`, `saved_card_rows`, `wallet_balance_text`, `wallet_pay_button`, `expander(label)`, `continue_button`, `select_first_saved_card()`.
- `automation/framework/pages/juice_shop/order_summary_page.py` — `OrderSummaryPage` for `#/order-summary`. Exposes `address_panel`, `payment_method_panel`, `order_summary_table`, `order_summary_rows`, `place_order_button`.
- `automation/framework/pages/juice_shop/order_completion_page.py` — `OrderCompletionPage` for `#/order-completion/<order-id>`. Exposes `heading`, `track_orders_link`, `basket_badge`, `order_id_from_url()`.
- `automation/test_data/juice_shop_local/checkout.yaml` — bender credentials, expected basket items + product ids, address, card, delivery options, payment expanders, order summary rows, order-id regex pattern.
- `automation/tests/ui/juice_shop/test_checkout_workflow.py` — the seven implemented tests.
- `automation/reports/automation/checkout_workflow_suite_implementation_report.md` — this report.

### Modified

- `automation/tests/conftest.py` — added:
  - `juice_shop_bender_credential` — `LoginCredential` loaded from `checkout.yaml`.
  - `juice_shop_checkout_data` — raw YAML map.
  - `juice_shop_bender_basket_reseeded` — **session-scoped** API-based basket reseed. Logs in via `/rest/user/login`, deletes existing basket items, POSTs the expected items via `/api/BasketItems`. Runs once per pytest session.
  - `juice_shop_authenticated_page` — function-scoped fixture that depends on the basket reseed, then performs UI login as bender and waits for the `#/search` redirect.
  - One fixture per checkout page object (basket, address, delivery, payment, order summary, order completion) — each constructed from `juice_shop_authenticated_page`.

The existing SauceDemo fixtures, page objects, tests, and the prior Juice Shop login_validation + anonymous_product_browsing tests were not touched.

## Implementation Highlights

### Basket re-seed via API

The single biggest infrastructure addition this conversion required. Per the BDD quality review's recommendation, the suite uses a **session-scoped API-based basket reseed fixture** (`juice_shop_bender_basket_reseeded`) to put bender's basket in a known state before any test runs.

Flow:

1. `POST /rest/user/login` with bender's seed credentials → JWT + basket id (3).
2. `GET /rest/basket/3` → current items.
3. For each existing item, `DELETE /api/BasketItems/<item_id>` → wipe.
4. For each expected item, `POST /api/BasketItems` with `{ProductId, BasketId, quantity}` → add.

Implementation lives in `tests/conftest.py` using Python's stdlib `urllib.request` to avoid a `requests` dependency. The fixture is session-scoped so it runs once per pytest run.

### Substitute item: Salesman Artwork → Apple Juice

The BDD spec's expected basket includes "Best Juice Shop Salesman Artwork" (product id 42). That product has a stock count of 1. Any prior order placement (including the MCP exploration session that produced the BDD spec in the first place, and any prior run of this test suite) drops it to 0. After that, the API rejects further attempts with `{"error":"We are out of stock! Sorry for the inconvenience."}`.

To make the suite self-sufficient on a previously-used Juice Shop instance, `checkout.yaml` substitutes "Apple Juice (1000ml)" (id 1, always in stock) for the Salesman Artwork. The basket COUNT (4 items) and qualitative assertions (badge matches row count; four-row Order Summary table; Total Price row equals item sum) are preserved. The literal Total Price string changes from `5058.47¤` (per the BDD spec) to `60.46¤` (per the substitute sum).

The proper fix is to restart Juice Shop to re-seed the DB, which manual operator action makes happen. This is documented as a tooling note in `checkout.yaml`'s `basket` section.

### Locator choices

| Element | Locator | Justification |
|---|---|---|
| Basket badge | `button[aria-label="Show the shopping cart"] .fa-layers-counter` | Juice Shop uses a FontAwesome layered counter, NOT a Material `mat-badge-content`. |
| Basket rows | `mat-row` | The basket uses Angular Material's `<mat-table>` web component, which renders `<mat-row>` (NOT standard `<table><tr>`). |
| Delivery / payment rows | `mat-row` | Same Material web-component pattern as basket. |
| Order Summary rows | `table.mat-table tr.mat-row` | Order Summary uses a real HTML `<table>` with class `mat-table` and rows with class `mat-row` (NOT the Material web component). |
| Address / Payment Method panels | `mat-card` filtered by has_text AND has_not_text | Nested mat-cards both contain the labels; exclude the outer wrapper by also requiring `has_not_text` of the sibling label. |
| Wallet Pay button | `get_by_role("button", name=re.compile(r"^Pay\\s+\\d"))` | Anchored regex to avoid matching "Other payment options" via accessible-name substring. |
| Continue buttons | `get_by_role("button", name="Proceed to ...")` by literal aria-label | The two off-by-one aria-labels (CW-305, CW-307) are NOT exercised here; both Continue buttons are located by their actual misleading labels. |
| Order id from URL | `re.compile(r"/order-completion/([0-9a-f]+-[0-9a-f]+)$")` against full URL | Python's `urlparse` treats `#/...` as the fragment without the `#`; matching against the full URL string is more robust. |

No XPath. No `data-test` fallbacks.

### Authentication

Each test logs in via the UI through the `juice_shop_authenticated_page` fixture. Alternative would be JWT injection (faster, ~0.5s saved per test). UI login was chosen here because it exercises the auth contract on every test run and the timing cost is small (~1s per test, 7 tests).

## Test Results

```
$ APP_ENV=local pdm run pytest tests/ui/juice_shop/test_checkout_workflow.py -v
...
============================== 7 passed in 36.18s ==============================
```

Full Juice Shop suite:

```
$ APP_ENV=local pdm run pytest tests/ui/juice_shop/ -v
...
============================= 23 passed in 46.01s ==============================
```

## Iteration Log (what failed first and why)

Six correctable issues surfaced. None required weakening any assertion.

### Issue 1 — Basket rows used `<table><tr>` selector, but Juice Shop uses `<mat-row>` (Locator Issue)

**Symptom:** CW-302 timed out waiting for `mat-card table tbody tr` filtered by image; found 0 elements.

**Root cause:** Juice Shop uses Angular Material's `<mat-table>` web component, which renders `<mat-row>` elements (not `<tr>`). My initial page object assumed standard HTML tables. The basket, delivery, and payment pages all use this pattern.

**Fix:** Updated `BasketPage.basket_rows` to `mat-row`. Same fix applied later to `DeliveryMethodPage.delivery_option_rows` and `PaymentSelectPage.saved_card_rows`.

### Issue 2 — Basket badge used `mat-badge-content`, but Juice Shop uses `.fa-layers-counter` (Locator Issue)

**Symptom:** CW-301 + CW-302 + CW-313 all failed when reading the basket badge.

**Root cause:** The header cart-button count is rendered by a FontAwesome layered counter (`<span class="fa-layers-counter">`), not a Material `<span class="mat-badge-content">`. My initial guess was Material-based.

**Fix:** Updated both `BasketPage.basket_badge` and `OrderCompletionPage.basket_badge` to use `.fa-layers-counter`.

### Issue 3 — Bender's basket was empty (Test Data Issue → API reseed fixture)

**Symptom:** Tests asserting `basket_rows count == 4` saw 0.

**Root cause:** The MCP exploration session earlier in this conversation placed an order using bender's account, which cleared the basket. Subsequent test runs got an empty basket.

**Fix:** Added a session-scoped API-based basket reseed fixture (`juice_shop_bender_basket_reseeded`). It logs in via `/rest/user/login`, deletes existing items, and POSTs the expected items via `/api/BasketItems`. This was already recommended in the BDD quality review's "environment-reset strategy" section.

### Issue 4 — Salesman Artwork is out of stock (Test Data Issue)

**Symptom:** After implementing the reseed fixture, the POST for product id 42 (Salesman Artwork) returned `{"error":"We are out of stock! Sorry for the inconvenience."}`.

**Root cause:** Salesman Artwork has stock count 1 in the seed. The MCP order earlier in this conversation consumed that single unit.

**Fix:** Substituted Apple Juice (id 1, always in stock) for Salesman Artwork in `checkout.yaml`. Total recomputed to `60.46¤`. Documented as a tooling note in `checkout.yaml`. The proper long-term fix is to restart Juice Shop (re-seed the DB).

### Issue 5 — Nested `.mdc-card` and `mat-card` strict-mode violations (Locator Issue)

**Symptom:** `mat-card` filtered by "Delivery Address" matched 2 elements on the order summary page (an outer wrapper mat-card that also contains payment-method content, and the inner address-specific mat-card).

**Fix:** Filter by `has_text="Delivery Address"` AND `has_not_text="Payment Method"` to pick only the inner address-specific card. Symmetric fix for the payment panel.

### Issue 6 — Order id regex matched empty `urlparse.fragment` (Framework Issue)

**Symptom:** `OrderCompletionPage.order_id_from_url()` raised "URL does not match pattern" against `'#/order-completion/130f-24ecff23601a760f'`.

**Root cause:** `urlparse('http://...#/...')` separates the `#` from the rest as the URL fragment; my regex included the literal `#` prefix and so failed against the fragment-only string.

**Fix:** Match against the full URL string (not the fragment) with a regex anchored to `/order-completion/<hex>-<hex>$`.

### Bonus observation — Post-order basket badge has refresh lag

The order-completion page's basket badge stays visually present (does not get removed) and refreshes its text from `4` to `0` within a few seconds of order placement. The badge is NOT removed entirely. My initial CW-313 assertion checked for "badge element absent" which was over-strict; the BDD spec literal "badge reads 0" was the correct contract. Fixed by using `expect(badge).to_have_text("0", timeout=5000)` so Playwright auto-waits for the refresh.

Could be considered a minor UX gap (badge could be removed entirely when count is 0), but the BDD spec accepts "reads 0" so it's not a defect here.

## Re-seed requirement

The suite is **self-seeding** thanks to the API reseed fixture. Each pytest run:

1. Logs in via API.
2. Wipes bender's basket via DELETE.
3. POSTs the 4 expected items.
4. Runs the tests (basket is in a known state).
5. The combined CW-312/313/314 test places one order at the end, emptying bender's basket.
6. Next pytest run starts the cycle over.

The one external dependency is that **Apple Juice (id 1), Raspberry Juice (id 4), OWASP Juice Shop Hoodie (id 19), and Berry Juice (id 51) must all remain in stock**. Juice Shop seeds them with effectively unlimited stock; the only stock-counted seed product is Salesman Artwork (id 42), which the spec deliberately avoids.

If the Juice Shop instance is rebuilt (DB rebuilt from `users.yml`), bender's seed basket will include the Salesman Artwork until the next order. The reseed fixture's DELETE-then-POST handles this transparently.

If bender's account is deleted or his id changes, the reseed fixture breaks — basket id 3 is hardcoded into the auth response handling. Could be parameterized; deferred until needed.

## Open Questions and Potential Defects

All open questions and potential defects from the BDD spec remain unchanged. None of Q1–Q9 / PD-1–PD-7 were resolved by this automation pass — converting `@needs-clarification` scenarios is deliberately deferred.

One observation from automation that didn't appear in the BDD spec:

- **PD-OBS-1** (Minor UX) — The header basket badge does not get removed when the count goes to 0 after order placement; it persists with text "0" instead. This could be intentional (consistent visual presence) or considered a minor UX gap (a zero-count badge has no information value). Recommend adding to the BDD spec as a low-priority UX clarification question.

## Adherence Checklist

- [x] Source spec referenced in every new test docstring.
- [x] Tests follow Arrange / Act / Assert with top-level `expect` assertions.
- [x] No `time.sleep` and no arbitrary `wait_for_timeout` introduced.
- [x] Page objects expose locators and actions; no business assertions hidden inside them.
- [x] Six new page objects (one per checkout route); no over-abstraction.
- [x] Fixtures named for the resource; live in `automation/tests/conftest.py`.
- [x] No hard-coded URLs, credentials, product names, or counts in tests. All literals come from `test_data/juice_shop_local/checkout.yaml`.
- [x] Test data lives under `automation/test_data/juice_shop_local/`.
- [x] Locators follow the priority order (role/name and Material classes); no XPath used.
- [x] Existing patterns reused (`BasePage`, the Juice Shop fixture pattern, the cookie-seed helper, the `LoginCredential` model from the prior login_validation pass).
- [x] Implementation report written.
- [x] No Cucumber/Behave artifacts introduced.
- [x] No private credentials committed — bender's credentials are publicly documented in Juice Shop's `users.yml`; same rationale as the SauceDemo demo accounts in `test_data/local/users.yaml`.
- [x] Per-run order placement is the only state mutation; the API reseed fixture handles cleanup automatically.
- [x] No automatic commits, pushes, or pull requests performed.

## Recommended Next Steps

1. **Decide Q1–Q9.** Especially Q9 (project-wide currency formatter), Q2 (aria-label off-by-one), Q8 (post-login redirect target). When they land, add CW-303, CW-305, CW-307, CW-311, CW-315, CW-318, CW-319 to a `@needs-clarification`-tagged lane.

2. **Restart Juice Shop locally and re-baseline.** With a freshly seeded DB, `checkout.yaml` could be restored to the BDD spec's original basket (with Salesman Artwork) so the suite exercises the exact items in the spec. The reseed fixture handles either basket.

3. **JWT injection optimization.** If suite runtime becomes an issue, the `juice_shop_authenticated_page` fixture could be reworked to inject a JWT cookie + localStorage directly instead of going through the UI login each test. Would save ~7s per run.

4. **Wallet flow + add-new-card + add-new-address.** Several deliberately-out-of-scope flows from this spec are good candidates for follow-up bounded sessions and conversions.

5. **Re-establish the original spec basket via DB restart.** Once Juice Shop is restarted locally, run `pytest -k checkout_workflow` once with the original `checkout.yaml` to confirm the suite still passes against the originally-asserted seed. Document either the original or substituted basket as the canonical fixture.
