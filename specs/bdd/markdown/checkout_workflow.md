# Feature: Checkout Workflow

## Business Goal

Let an authenticated Juice Shop customer carry their basket through a four-step checkout pipeline (address → delivery → payment → review) and place an order that the backend records, the basket clears, and the user gets a confirmation page with a stable order ID. The pipeline is the revenue path; any regression in any step blocks every shopper.

This spec also locks several v20.0.0 quirks observed during exploration so they cannot drift silently: a basket-page floating-point total, two off-by-one aria-labels on Continue buttons, a stray-quote string-formatting bug in the payment summary, mixed decimal precision on the order completion page, and chatty `whoami` calls. None of those quirks block checkout from completing today; they are pinned as "lock current behavior" pending product-owner decisions.

## Source Material

- Exploration session: `sessions/mcp-exploration/juice-shop/checkout-workflow_session.md`
- Predecessor sessions: `sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md`, `sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md`, `sessions/mcp-exploration/juice-shop/login-validation_session.md`
- Browser/MCP observations: `.playwright-mcp/page-2026-05-25T19-17-14-993Z.yml` (post-login redirect), `.playwright-mcp/page-2026-05-25T19-17-38-064Z.yml` (basket page with FP total), `.playwright-mcp/page-2026-05-25T19-18-13-852Z.yml` (address select), `.playwright-mcp/page-2026-05-25T19-18-39-570Z.yml` (delivery method), `.playwright-mcp/page-2026-05-25T19-19-09-366Z.yml` (payment), `.playwright-mcp/page-2026-05-25T19-19-44-677Z.yml` (order summary with stray quote), `.playwright-mcp/page-2026-05-25T19-20-42-372Z.yml` (order completion).
- Network captures (filtered): `POST /rest/user/login → 200`, `POST /rest/basket/3/checkout → 200`, `GET /rest/track-order/130f-1a42625a87f16189 → 200`, plus `/api/Addresss`, `/api/Deliverys`, `/api/Cards`, `/api/Quantitys` (note mis-pluralizations).
- Related notes: bender is the publicly documented Juice Shop seed user (`users.yml`) — see the predecessor session for seed-credential disclosure rationale. The "Login Bender" Score Board challenge is solved as a side effect of authenticating; this is intentional Juice Shop CTF surface and not a defect.

## Assumptions

- The seed credential `bender@juice-sh.op` / `OhG0dPlease1nsertLiquor!` is intact on the target instance. If the seed is rotated, every scenario in this spec needs re-baselining.
- Bender's pre-seeded basket contains exactly the four items listed in Test Data (total `5058.47¤` after rounding, `5058.469999999999¤` unrounded on the basket page). If the seed changes, every assertion that names a product, a price, or the total needs re-baselining. Capture this set in `expected_seed.json` before automating.
- Bender's pre-seeded address (Robot Arms Apts 42, New New York) and saved card (`************6208`, expiry `2/2081`) are present. The session did not exercise add-new-address or add-new-card flows; those are separate workflows.
- Placing an order on the local instance inserts an order row into the local SQLite DB and is not destructive in any external sense (no real payment processor is contacted). The user explicitly authorized the submission in-session.
- The CTF-challenge banner that appears on login ("You successfully solved a challenge: Login Bender") is expected Juice Shop behavior. It is treated as project-context, not as a Gherkin assertion.
- The Order Summary review page is the last opportunity for a user to back out before commitment. Scenarios that need to navigate to this screen *without* placing an order should reach `#/order-summary` and stop there.
- Order IDs are server-generated in the form `<hex>-<hex>` (e.g. `130f-1a42625a87f16189`). Scenarios assert this pattern rather than a literal id.

## Open Questions

- **Q1** — Should the basket-page total be rounded to 2 decimals like every other view? (C-01 → CW-303)
- **Q2** — Should the Address and Delivery Continue buttons' aria-labels name the next step instead of the current step? (C-02 → CW-305 / CW-307)
- **Q3** — Is the `Card Holder" Bender` stray-quote rendering intentional or a string-template bug? (C-03 → CW-311)
- **Q4** — Should the Tweet share intent strip per-product detail? (C-06 → CW-316)
- **Q5** — Should unit prices on the order-completion line table use 2-decimal precision consistently? (C-07 → CW-315)
- **Q6** — What is the intended `whoami` call budget per checkout flow? (C-08 → CW-317)
- **Q7** — Should the collapsed Add-new-card expander hide its option elements from the accessibility tree? (C-10 → CW-318)
- **Q8** — Cross-feature consistency: should the post-login redirect land on `#/` rather than `#/search`, and should the brand button (per prior session B-02) do the same? (C-11 → CW-319 and the anonymous-product-browsing spec's APB-113)
- **Q9** — Are the multiple decimal-rendering inconsistencies (C-01, C-07) symptoms of a missing project-wide currency formatter that should be introduced before automating any of the lock-current display scenarios?

## Potential Defects or Ambiguities

- **PD-1 (Display)** — Basket page renders the total as `5058.469999999999¤` (JavaScript floating-point sum without rounding). Every subsequent view shows `5058.47¤`. Tied to CW-303. Severity: Low.
- **PD-2 (Accessibility / UX)** — Two checkout Continue buttons have aria-labels that name the *current* step rather than the destination step. Tied to CW-305 and CW-307. Severity: Medium. Screen-reader users will be told the wrong destination.
- **PD-3 (Display)** — Payment Method panel on the order-summary page renders `Card Holder" Bender` with a stray `"` character. Tied to CW-311. Severity: Low.
- **PD-4 (Privacy)** — Tweet share intent on the order-completion page embeds the full per-order product list. Acceptable for a CTF training app, flagged here for any export. Tied to CW-316. Severity: Low / Informational.
- **PD-5 (Display)** — Order-completion line table mixes `5000¤` (unit) and `5000.00¤` (line total) for the same item. Tied to CW-315. Severity: Low.
- **PD-6 (Performance / Networking)** — `/rest/user/whoami` is called 5+ times per checkout flow. Likely SPA subscription churn; carries forward as a kin of B-09 (triple-fetch on reviews) from the prior anonymous-product-browsing session. Tied to CW-317. Severity: Low.
- **PD-7 (Accessibility)** — Collapsed "Add new card" expander on the payment page exposes 32 month/year option elements into the accessibility tree even when no card-entry form is visible. Tied to CW-318. Severity: Low.

## Scenarios

### Scenario: Successful login redirects to /search and surfaces basket badge

**Scenario ID:** CW-301
**Tags:** `@ui` `@smoke` `@auth` `@checkout` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Smoke test of the entry into the authenticated shopping experience. Locks the post-login redirect target and the basket-badge wiring against bender's pre-seeded basket.

#### Given

- An anonymous user is on the login page with no token in browser storage.

#### When

- The user submits the seed credentials `bender@juice-sh.op` / `OhG0dPlease1nsertLiquor!`.

#### Then

- The browser receives an HTTP 200 response to the login request.
- A JWT is stored in browser local storage under the key `token`.
- The URL becomes `#/search`.
- The header basket badge reads `4` (matching bender's seed).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email | `bender@juice-sh.op` | Juice Shop seed (`users.yml`) | Publicly documented |
| password | `OhG0dPlease1nsertLiquor!` | Juice Shop seed (`users.yml`) | Publicly documented |
| Expected basket badge | 4 | Bender's seed | Will need re-baselining if seed changes |

#### Observed Evidence

- Action Timeline Steps 2–3: `POST /rest/user/login → 200`; URL change to `#/search`; banner "You successfully solved a challenge: Login Bender" appeared; `localStorage.token` populated; basket badge `4`.

#### Notes

- The "Login Bender" challenge banner is intentional Juice Shop CTF surface; it is acknowledged as expected behavior, not pinned by a separate scenario.

---

### Scenario: Basket page route, owner heading, and contents table

**Scenario ID:** CW-302
**Tags:** `@ui` `@checkout` `@basket` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Locks the basket-route contract. The basket page is a dedicated route, not a modal — tests that assume a panel pop-up will fail otherwise.

#### Given

- An authenticated user with a non-empty basket.

#### When

- The user clicks the shopping cart button in the header.

#### Then

- The URL becomes `#/basket`.
- The heading text includes the authenticated email (e.g. "Your Basket (bender@juice-sh.op)").
- The basket contents table contains one row per product, each with image, name, quantity controls, line price, and a delete control.
- The basket badge in the header equals the row count.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Authenticated email | `bender@juice-sh.op` | CW-301 setup | — |
| Expected row count | 4 | Bender's seed | Re-baseline on seed drift |

#### Observed Evidence

- Action Timeline Step 4: clicked the cart icon; URL changed to `#/basket`; heading "Your Basket (bender@juice-sh.op)"; four rows visible.

---

### Scenario: Basket total renders an unrounded floating-point sum (lock current behavior)

**Scenario ID:** CW-303
**Tags:** `@ui` `@checkout` `@basket` `@needs-clarification` `@potential-defect`
**Automation Priority:** High
**Priority Rationale:** Pins PD-1 as a regression target. Failure means the basket page started rounding (the desired state if Q1 lands there).

#### Given

- An authenticated user is on the basket page with bender's pre-seeded basket.

#### When

- The user inspects the Total Price.

#### Then

- The Total Price string contains the literal substring `5058.46` (the unrounded floating-point result of `4.99 + 49.99 + 5000 + 3.49`).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Items                | Raspberry Juice 4.99 / Hoodie 49.99 / Salesman Artwork 5000 / Berry Juice 3.49 | Bender's seed | — |
| Mathematical total | 5058.47 | Calculated | What the user expects |
| Currently displayed | 5058.469999999999¤ | Observed | What the page actually shows |

#### Observed Evidence

- Action Timeline Step 4: snapshot of `#/basket` showed `Total Price: 5058.469999999999¤`. Pages reached in Steps 11 and 14 showed the same total rounded to `5058.47¤`.

#### Notes

- This is a "lock current behavior" scenario. If Q1 resolves to "round the basket total", flip the substring assertion to `5058.47¤` and re-tag without `@needs-clarification`.

---

### Scenario: Address selection enables Continue

**Scenario ID:** CW-304
**Tags:** `@ui` `@checkout` `@address` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Foundational selection contract.

#### Given

- An authenticated user has clicked Checkout from the basket and is on the address-select page.

#### When

- The user clicks the radio button for a saved address.

#### Then

- The Continue button becomes enabled (DOM `disabled === false`).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Selected address | Bender, Robot Arms Apts 42, NN 10001, Planet Earth | Bender's seed | — |

#### Observed Evidence

- Action Timeline Step 6: radio became `checked`; Continue button `disabled === false`.

---

### Scenario: Address Continue aria-label is wrong but navigates to delivery-method (lock current behavior)

**Scenario ID:** CW-305
**Tags:** `@ui` `@a11y` `@checkout` `@address` `@navigation` `@needs-clarification` `@potential-defect`
**Automation Priority:** Medium
**Priority Rationale:** Pins PD-2 first instance. Failure means the aria-label was fixed (the desired state if Q2 lands there).

#### Given

- An authenticated user is on the address-select page with a selected address.

#### When

- The user inspects the Continue button and then clicks it.

#### Then

- The button's accessible name is exactly "Proceed to payment selection".
- Clicking it navigates to `#/delivery-method` (not to any payment route).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Page-state assertion |

#### Observed Evidence

- Action Timeline Steps 5–7: address page Continue carried aria-label `"Proceed to payment selection"`; clicking it landed on `#/delivery-method`.

---

### Scenario: Delivery options expose three speeds with prices and durations

**Scenario ID:** CW-306
**Tags:** `@ui` `@checkout` `@delivery` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Pricing contract for the visible delivery menu.

#### Given

- An authenticated user has progressed from address-select to `#/delivery-method`.

#### When

- The user inspects the "Choose a delivery speed" table.

#### Then

- The table contains exactly three rows, in this order: One Day Delivery / 0.99¤ / 1 day, Fast Delivery / 0.50¤ / 3 days, Standard Delivery / 0.00¤ / 5 days.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Expected options | (as above) | App seed / config | — |

#### Observed Evidence

- Action Timeline Step 8: snapshot of `#/delivery-method` listed the three options with the prices and durations enumerated above.

---

### Scenario: Delivery Continue aria-label is wrong but navigates to payment (lock current behavior)

**Scenario ID:** CW-307
**Tags:** `@ui` `@a11y` `@checkout` `@delivery` `@navigation` `@needs-clarification` `@potential-defect`
**Automation Priority:** Medium
**Priority Rationale:** Pins PD-2 second instance. Paired with CW-305.

#### Given

- An authenticated user is on `#/delivery-method` with Standard Delivery selected.

#### When

- The user inspects the Continue button and then clicks it.

#### Then

- The button's accessible name is exactly "Proceed to delivery method selection".
- Clicking it navigates to `#/payment/shop` (not back to delivery method).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Selected delivery method | Standard Delivery (0.00¤, 5 days) | Tester | Cheapest option |

#### Observed Evidence

- Action Timeline Steps 8–10: Continue's aria-label was `"Proceed to delivery method selection"`; clicking it landed on `#/payment/shop`.

---

### Scenario: Payment screen exposes saved card, wallet section, and three expanders

**Scenario ID:** CW-308
**Tags:** `@ui` `@checkout` `@payment` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Locks the payment-screen surface against accidental removal of one of the payment paths.

#### Given

- An authenticated user is on `#/payment/shop`.

#### When

- The user inspects the page.

#### Then

- Exactly one saved-card row is present, with the visible card identifier `************6208`, the cardholder name "Bender", and the expiry "2/2081".
- A Wallet section is present with the current wallet balance and a "Pay" button that displays the order total.
- Three expanders are present, labelled: "Add new card", "Add a coupon", and "Other payment options".

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Saved card | `************6208` / Bender / 2/2081 | Bender's seed | — |
| Wallet balance | 0.00 | Bender's seed | Pay-by-wallet remains disabled in this state |

#### Observed Evidence

- Action Timeline Step 11: snapshot of `#/payment/shop` matched the elements above.

---

### Scenario: Payment Continue aria-label is correct

**Scenario ID:** CW-309
**Tags:** `@ui` `@a11y` `@checkout` `@payment` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Contrast with CW-305 / CW-307; this button is labelled correctly today. Pinning it protects against the easy mistake of "fix" the right one alongside the wrong ones.

#### Given

- An authenticated user is on `#/payment/shop` with a saved-card radio selected.

#### When

- The user inspects the Continue button.

#### Then

- The button's accessible name is exactly "Proceed to review".

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | — |

#### Observed Evidence

- Action Timeline Steps 12–13: Continue carried aria-label `"Proceed to review"`; clicking it navigated to `#/order-summary`.

---

### Scenario: Order summary review screen contents

**Scenario ID:** CW-310
**Tags:** `@ui` `@checkout` `@review` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Locks the review-screen contract. The review screen is the last point before commitment; missing data here would be a serious UX regression.

#### Given

- An authenticated user has completed address, delivery, and payment selection.

#### When

- The user lands on `#/order-summary`.

#### Then

- An Address panel matches the chosen address.
- A Payment Method panel contains the substring "Card ending in 6208".
- An Order Summary sub-table contains exactly four rows, in this order: Items / Delivery / Promotion / Total Price, each with a 2-decimal currency value.
- A primary action button is present that submits the order.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Address | Bender / Robot Arms Apts 42 / Planet Earth | Bender's seed | — |
| Card | ending in 6208 | Bender's seed | — |
| Items | 5058.47¤ | Bender's seed total, rounded | — |
| Delivery | 0.00¤ | Standard Delivery selected | — |
| Promotion | 0.00¤ | No coupon applied | — |
| Total | 5058.47¤ | Items + Delivery − Promotion | — |

#### Observed Evidence

- Action Timeline Steps 13–14: snapshot of `#/order-summary` matched the elements above.

---

### Scenario: Order summary payment method shows stray quote (lock current behavior)

**Scenario ID:** CW-311
**Tags:** `@ui` `@checkout` `@review` `@needs-clarification` `@potential-defect`
**Automation Priority:** Medium
**Priority Rationale:** Pins PD-3 as a regression target. Failure means the stray-quote string-template bug was fixed (the desired state if Q3 lands there).

#### Given

- An authenticated user is on `#/order-summary`.

#### When

- The user inspects the Payment Method panel.

#### Then

- The panel contains the literal substring `Card Holder" Bender` (with the stray double-quote between "Holder" and the name).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Cardholder | Bender | Bender's seed | — |

#### Observed Evidence

- Action Timeline Step 14: snapshot of `#/order-summary` showed `Card Holder" Bender`. DOM read confirmed the literal `"`.

---

### Scenario: Order placement returns 200 and navigates to completion

**Scenario ID:** CW-312
**Tags:** `@ui` `@api` `@checkout` `@order-placement` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Pins the order-placement API contract and the success-route contract. This is the revenue moment; any regression here breaks every shopper.

#### Given

- An authenticated user is on `#/order-summary` ready to commit.

#### When

- The user clicks the "Place your order and pay" button.

#### Then

- Exactly one `POST` request is sent to `/rest/basket/<basket-id>/checkout`.
- That request returns HTTP 200.
- The URL becomes `#/order-completion/<hex>-<hex>`, where each `<hex>` is a hexadecimal segment.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Backend assertion |

#### Observed Evidence

- Action Timeline Step 16: `POST /rest/basket/3/checkout → 200`; URL became `#/order-completion/130f-1a42625a87f16189`.

#### Notes

- Tests must assert the order-id pattern via regex, not a literal id.

---

### Scenario: Post-order basket badge is zero

**Scenario ID:** CW-313
**Tags:** `@ui` `@checkout` `@order-placement` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Cheap UX assertion that the basket actually empties when the order ships. If this regresses, users see their old basket on the next visit.

#### Given

- An authenticated user has just placed an order.

#### When

- The user is on the order-completion page.

#### Then

- The header basket badge reads `0`.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | — |

#### Observed Evidence

- Action Timeline Step 16: snapshot of `#/order-completion/...` showed basket badge `0`.

---

### Scenario: Order completion page contains a Track Orders link with matching id

**Scenario ID:** CW-314
**Tags:** `@ui` `@checkout` `@order-placement` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Pins the order-id propagation between the URL path of the completion page and the Track Orders link.

#### Given

- An authenticated user is on `#/order-completion/<order-id>`.

#### When

- The user inspects the "Track Orders" link.

#### Then

- The link's `href` ends with `?id=<order-id>` where `<order-id>` matches the path segment of the current URL.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Read order-id from URL at runtime |

#### Observed Evidence

- Action Timeline Step 16: completion URL `#/order-completion/130f-1a42625a87f16189`; Track Orders link `/url: "#/track-result/new?id=130f-1a42625a87f16189"`.

---

### Scenario: Order completion line total has mixed decimal precision (lock current behavior)

**Scenario ID:** CW-315
**Tags:** `@ui` `@checkout` `@order-placement` `@needs-clarification` `@potential-defect`
**Automation Priority:** Medium
**Priority Rationale:** Pins PD-5 as a regression target.

#### Given

- An authenticated user has just placed an order including "Best Juice Shop Salesman Artwork".

#### When

- The user inspects that product's row on the order completion page.

#### Then

- The unit price cell displays exactly `5000¤` (no decimals).
- The line total cell displays exactly `5000.00¤` (two decimals).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Product | Best Juice Shop Salesman Artwork | Bender's seed | — |
| Unit price | 5000¤ | Observed | — |
| Line total | 5000.00¤ | Observed | — |

#### Observed Evidence

- Action Timeline Step 17: snapshot of `#/order-completion/...` showed the row "Best Juice Shop Salesman Artwork 5000¤ 1 5000.00¤".

---

### Scenario: Tweet share intent embeds the full product list

**Scenario ID:** CW-316
**Tags:** `@ui` `@checkout` `@order-placement` `@privacy` `@needs-clarification` `@potential-defect` `@manual-review`
**Automation Priority:** Do Not Automate
**Priority Rationale:** Defect investigation pending Q4. Automating the current behavior locks an outcome whose desired state is undecided.

#### Given

- An authenticated user is on the order-completion page after placing an order.

#### When

- The user inspects the Tweet share link.

#### Then

- (Currently observed) the link's `href` is a `twitter.com/intent/tweet` URL whose `text` query parameter contains a URL-encoded list of every purchased product name.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Purchased products | (per bender's seed basket) | App seed | — |

#### Observed Evidence

- Action Timeline Step 17: snapshot showed Tweet link `https://twitter.com/intent/tweet?text=I just purchased%0a- Raspberry Juice (1000ml)%0a- OWASP Juice Shop Hoodie%0a- Best Juice Shop Salesman Artwork%0a- Berry Juice (1000ml)%0afrom @owasp_juiceshop&hashtags=security`.

#### Notes

- Decision pending Q4. If "share generic copy only", flip the assertion and retire the per-product list expectation.

---

### Scenario: Whoami endpoint is called multiple times per checkout flow (defect investigation)

**Scenario ID:** CW-317
**Tags:** `@api` `@performance` `@checkout` `@needs-clarification` `@potential-defect` `@manual-review`
**Automation Priority:** Do Not Automate
**Priority Rationale:** Defect investigation pending Q6 (intended `whoami` call budget).

#### Given

- An authenticated user starts a single end-to-end checkout flow (basket → address → delivery → payment → review → place order).

#### When

- The flow runs to completion.

#### Then

- (Currently observed) five or more `GET /rest/user/whoami` requests are issued across the flow.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Currently observed count | ≥ 5 | Network capture | Expected budget pending Q6 |

#### Observed Evidence

- Action Timeline Step 17: filtered network log included `whoami` entries at indices 1, 2, 5, 6, 10, 23 (six in total).

#### Notes

- Decision pending Q6. If "1 whoami per flow is the budget", flip the assertion to "exactly 1" and promote to High.

---

### Scenario: Collapsed Add-new-card expander leaks options into the accessibility tree (lock current behavior)

**Scenario ID:** CW-318
**Tags:** `@ui` `@a11y` `@checkout` `@payment` `@needs-clarification` `@potential-defect`
**Automation Priority:** Medium
**Priority Rationale:** Pins PD-7.

#### Given

- An authenticated user is on `#/payment/shop` and has NOT expanded the "Add new card" section.

#### When

- The user (or assistive technology) inspects the accessibility tree below the expander.

#### Then

- The accessibility tree contains option elements for months "1" through "12".
- The accessibility tree contains option elements for years "2080" through "2099".

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Expander state | collapsed | Default | — |

#### Observed Evidence

- Action Timeline Step 11: snapshot of `#/payment/shop` exposed 12 month options and 20 year options below the collapsed "Add new card" affordance.

#### Notes

- If Q7 resolves to "hide collapsed contents", flip the assertion to "no option elements visible to assistive tech below the collapsed expander".

---

### Scenario: Post-login redirect target is /search

**Scenario ID:** CW-319
**Tags:** `@ui` `@auth` `@navigation` `@needs-clarification`
**Automation Priority:** Medium
**Priority Rationale:** Locks the observed post-login redirect target. Paired conceptually with the predecessor anonymous-product-browsing spec's APB-113 (brand button lands on `#/search`). Q8 should decide both together.

#### Given

- An anonymous user submits valid credentials from `#/login`.

#### When

- The login succeeds.

#### Then

- The URL becomes `#/search` (not `#/`).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| email | `bender@juice-sh.op` | Juice Shop seed | — |
| password | `OhG0dPlease1nsertLiquor!` | Juice Shop seed | — |

#### Observed Evidence

- Action Timeline Step 3: URL after `POST /rest/user/login → 200` was `#/search`.

#### Notes

- If Q8 resolves to "land on `#/`", flip the assertion.

---

### Scenario: Order ID is reachable via track-order endpoint (informational)

**Scenario ID:** CW-320
**Tags:** `@security` `@idor` `@manual-review`
**Automation Priority:** Do Not Automate
**Priority Rationale:** Intentional Juice Shop CTF surface. Documented to make the surface visible; do not export to non-CTF products.

#### Given

- An order has been placed.

#### When

- A request is made to `GET /rest/track-order/<order-id>` without an additional ownership re-check.

#### Then

- (Currently observed) the request returns 200 with the order details.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Order ID | `130f-1a42625a87f16189` | Step 16 | One example |

#### Observed Evidence

- Action Timeline Step 17: network entry `GET /rest/track-order/130f-1a42625a87f16189 → 200`.

#### Notes

- This is the well-known Juice Shop "View another user's shopping basket" / IDOR challenge surface. Recorded as an awareness scenario, not as a regression target. The downstream automation skill should NOT automate this.
