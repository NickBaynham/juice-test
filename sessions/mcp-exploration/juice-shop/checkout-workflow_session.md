# MCP Exploration Session: Checkout Workflow

## Session Metadata

| Field | Value |
|---|---|
| Application | OWASP Juice Shop (v20.0.0) |
| Target URL | http://127.0.0.1:3000/#/ |
| Workflow | Authenticated checkout (basket → address → delivery → payment → review → order placement → confirmation) |
| Tooling | Claude Code + Playwright MCP (`@playwright/mcp` latest) |
| Browser | Chromium (Playwright MCP managed) |
| Date | 2026-05-25 |
| Tester | Claude Code agent, human-directed |
| Predecessor sessions | [app_reconnaissance_session.md](./app_reconnaissance_session.md), [anonymous-product-browsing_session.md](./anonymous-product-browsing_session.md), [login-validation_session.md](./login-validation_session.md) |

## Exploration Scope

Bounded, authenticated, end-to-end walkthrough of the Juice Shop checkout pipeline for a user with a pre-seeded basket, address, and payment card. Driven by the explicit user request `mcp-exploratory-testing:mcp-exploratory-testing checkout-workflow` plus inline user authorization to place an actual order against the local instance.

In scope:

- Login as the publicly documented seed user `bender@juice-sh.op`.
- Basket page contents and the floating-point total display.
- Step 1 of checkout: address selection.
- Step 2 of checkout: delivery method selection.
- Step 3 of checkout: payment selection (saved card and other payment surfaces).
- Step 4 of checkout: order review.
- Order placement and the post-order confirmation screen.
- API surface incidentally observed during the flow.
- Persistent CTF-challenge banner introduced at login.

Stop condition: reach the order-completion screen and capture network and console signals around it. Do not click "Track Orders" (separate workflow). Do not exercise the Tweet share intent. Do not exercise "Add new card", "Add a coupon", or "Other payment options" (separate workflows).

## Out of Scope

- Adding items to the basket (its own workflow — `add-to-basket-anonymous` and `add-to-basket-authenticated` are recommended follow-up sessions). The session uses bender's pre-seeded basket.
- Removing or re-quantifying items in the basket (the basket page exposes those controls but they were not exercised).
- "Add new address" flow.
- "Add new card" flow.
- "Add a coupon" flow.
- "Other payment options" flow (collapsed expander).
- Wallet top-up and wallet payment.
- "Track Orders" page.
- Order export / Twitter share / Print.
- Logout (deliberately left logged in so the test environment stays in a predictable state for a follow-up session if the user wants one).
- Any of the Juice Shop CTF challenges (the Login-Bender challenge was solved as a side effect of authenticating, but it was not the target).

## Assumptions

- The seed credential `bender@juice-sh.op` / `OhG0dPlease1nsertLiquor!` is intact in this instance. Verified during step 3 of the timeline (200 OK on `POST /rest/user/login`).
- Bender's pre-seeded basket contents are part of the test surface. They were not added in this session; they were already on the account.
- Placing an order on this local instance is non-destructive in the practical sense: it inserts an order row into the local SQLite DB but does not contact any real payment processor and does not affect any external system. The user explicitly authorized the submission in-session.
- The CTF-challenge banner that appears on login ("You successfully solved a challenge: Login Bender") is expected Juice Shop behavior. It is recorded as a project-context observation, not as an anomaly.

## Test Data Used

| Data Item | Value | Source | Notes |
|---|---|---|---|
| Target URL | http://127.0.0.1:3000/#/ | Inherited from prior sessions | Local Juice Shop instance |
| Email | `bender@juice-sh.op` | Publicly documented seed | Juice Shop ships this in `users.yml` |
| Password | `OhG0dPlease1nsertLiquor!` | Publicly documented seed | Same source |
| Pre-seeded basket | Raspberry Juice (1000ml) × 1 @ 4.99¤; OWASP Juice Shop Hoodie × 1 @ 49.99¤; Best Juice Shop Salesman Artwork × 1 @ 5000¤; Berry Juice (1000ml) × 1 @ 3.49¤ | Bender's seed account | 4 items, total 5058.47¤ |
| Pre-seeded address | Bender / Robot Arms Apts 42, New New York, NN 10001 / Planet Earth / Phone 797675345 | Bender's seed account | One address only |
| Pre-seeded payment card | `************6208`, Bender, expiry `2/2081` | Bender's seed account | Future expiry by 56 years; clearly fake |
| Delivery method selected | Standard Delivery (0.00¤, 5 days) | Tester choice | Cheapest option |
| Payment method selected | Saved card `************6208` | Tester choice | Only saved card |
| Order ID returned | `130f-1a42625a87f16189` | Server-generated | Embedded in `#/order-completion/...` URL |

## Pages Observed

### BasketPage (`#/basket`)

**URL:** `http://127.0.0.1:3000/#/basket`
**Purpose:** Show the authenticated user's current basket; allow quantity adjustment, item removal, and entry into the checkout flow.

#### Observed Elements

- Heading "Your Basket (bender@juice-sh.op)" — owner-identifying.
- Table of items, one row per product: thumbnail image, name (twice — once in the image alt-text cell, once in a name cell), quantity with minus / plus buttons and a numeric label, line price, and a trash-can delete button.
- "Total Price: 5058.469999999999¤" — the floating-point total surfaces unrounded here.
- "Checkout" button (large primary).
- "You will gain 505 Bonus Points from this order!" — loyalty info.
- A persistent challenge banner introduced at login ("Login Bender") with a "Jump to related coding challenge" affordance and an "X" dismiss button.

#### Actions Available

- Increment / decrement item quantity.
- Delete an item.
- Click Checkout.
- Dismiss the challenge banner.

#### Candidate Assertions

- The basket page URL is `#/basket`.
- The heading text includes the authenticated email.
- The total price string contains the digit sequence `5058.46` (a floating-point artifact of the seed totals; see anomaly C-01).
- The basket badge in the header matches the row count.
- The Checkout button is enabled when at least one item is present.

#### Notes

- Floating-point arithmetic surfaces unrounded in this view but is rounded on the payment and order-summary views (C-01).

### AddressSelectPage (`#/address/select`)

**URL:** `http://127.0.0.1:3000/#/address/select`
**Purpose:** Choose a delivery address from saved addresses, or add a new one.

#### Observed Elements

- Heading "Select an address".
- Table listing one row per saved address (Bender: Name, Street, Country) with a leading radio button.
- "Add New Address" button.
- "Continue" button (aria-label `"Proceed to payment selection"` — incorrect; actually navigates to delivery method).

#### Actions Available

- Select an address radio button.
- Click "Add New Address" to open a new-address form (not exercised).
- Click Continue (disabled until a radio is selected).

#### Candidate Assertions

- Selecting any address radio enables the Continue button.
- After Continue, URL becomes `#/delivery-method`.

#### Notes

- The Continue button aria-label is wrong (anomaly C-02).

### DeliveryMethodPage (`#/delivery-method`)

**URL:** `http://127.0.0.1:3000/#/delivery-method`
**Purpose:** Confirm the selected delivery address and pick a delivery speed.

#### Observed Elements

- Heading "Delivery Address" with the selected address details and phone number.
- Heading "Choose a delivery speed" with a table of three radio options: One Day Delivery (0.99¤, 1 day, rocket icon), Fast Delivery (0.50¤, 3 days, shipping-fast icon), Standard Delivery (0.00¤, 5 days, truck icon).
- "Back" and "Continue" buttons. Continue's aria-label is `"Proceed to delivery method selection"` — incorrect; actually navigates to payment.

#### Actions Available

- Select a delivery method radio.
- Go back to address selection.
- Continue.

#### Candidate Assertions

- The page exposes exactly three delivery options with the prices and expected-delivery durations enumerated above.
- After Continue, URL becomes `#/payment/shop`.

#### Notes

- Table header rendering quirk: the first two columnheader cells have no text. Screen-reader announcement of the table header row will be "Price Expected Delivery" with two empty leading columns. Not exercised exhaustively; recorded for follow-up a11y attention.

### PaymentSelectPage (`#/payment/shop`)

**URL:** `http://127.0.0.1:3000/#/payment/shop`
**Purpose:** Pick a payment method (saved card, wallet, coupon, or other).

#### Observed Elements

- Heading "My Payment Options".
- Table of saved cards with a leading radio (Bender's `************6208`, expiry `2/2081`).
- "Add new card" expander (collapsed; not exercised).
- "Pay using wallet" section with "Wallet Balance 0.00" and a disabled "Pay 5058.47¤" button.
- "Add a coupon" expander (collapsed).
- "Other payment options" expander (collapsed).
- "Back" and "Continue" buttons. Continue's aria-label is `"Proceed to review"` (this one is correct).
- Helper text below the Continue button: "You can review this order before it is finalized."

#### Actions Available

- Select a saved-card radio.
- Expand "Add new card", "Add a coupon", or "Other payment options".
- Use wallet (disabled here because balance is 0.00).
- Continue to review.

#### Candidate Assertions

- The total displayed on the wallet "Pay" button matches the order total to 2 decimals (`5058.47¤`).
- After selecting a card radio, the Continue button enables.
- After Continue, URL becomes `#/order-summary`.

#### Notes

- The "Add new card" expander exposes all month options (1–12) and year options (2080–2099) into the accessibility tree even when collapsed. Screen-reader users navigating the form may encounter unexpected option elements (recorded as anomaly C-10).
- The page-level total here (5058.47¤) is correctly rounded; only the basket page leaks the floating-point representation.

### OrderSummaryPage (`#/order-summary`)

**URL:** `http://127.0.0.1:3000/#/order-summary`
**Purpose:** Final review before commitment.

#### Observed Elements

- "Delivery Address" panel.
- "Payment Method" panel with `Card ending in 6208` and `Card Holder" Bender` (note the stray `"`; see anomaly C-03).
- Basket items table (read-only — quantity controls and delete buttons not present here).
- "Order Summary" sub-table: Items, Delivery, Promotion, Total Price — all 2-decimal formatted (`5058.47¤`, `0.00¤`, `0.00¤`, `5058.47¤`).
- "Place your order and pay" button with aria-label `"Complete your purchase"`.
- "You will gain 505 Bonus Points from this order!" (future tense).

#### Actions Available

- Place the order.
- (Likely) Back; not exercised.

#### Candidate Assertions

- The Order Summary sub-table contains exactly four rows: Items, Delivery, Promotion, Total Price.
- The total in the Order Summary equals the total on the basket page (modulo rounding; see C-01).
- Clicking the "Place your order and pay" button navigates to `#/order-completion/<order-id>`.

#### Notes

- The payment summary's stray quote (`Card Holder" Bender`) was reproducible across both the snapshot and a direct DOM read.

### OrderCompletionPage (`#/order-completion/<order-id>`)

**URL:** `http://127.0.0.1:3000/#/order-completion/130f-1a42625a87f16189`
**Purpose:** Confirm a successful order and offer follow-up actions.

#### Observed Elements

- Heading "Thank you for your purchase!".
- Confirmation copy: "Your order has been placed and is being processed. You can check for status updates on our Track Orders page."
- "Track Orders" link → `#/track-result/new?id=130f-1a42625a87f16189`. The same order ID appears in both the path of the current URL and the `id` query parameter of the link.
- Delivery details: "Your order will be delivered in 5 days." plus the address.
- "Order Summary" group with:
  - Tweet share link to `https://twitter.com/intent/tweet?text=I+just+purchased%0a-+...+from+@owasp_juiceshop&hashtags=security` containing the full product list.
  - Print order confirmation button.
- Per-line order table (Product, Price, Quantity, Total Price).
- Nested summary sub-table (Items, Delivery, Promotion, Total Price; all 2-decimal formatted).
- "You have gained 505 Bonus Points from this order!" (past tense — matches the order having been placed).
- Header basket badge: now `0`.

#### Actions Available

- Click Track Orders.
- Click Tweet (opens X/Twitter intent — not exercised).
- Click Print.

#### Candidate Assertions

- After order placement, the URL path matches `#/order-completion/<hex>-<hex>`.
- After order placement, the basket badge in the header is `0`.
- The post-order summary table contains every item from the pre-submit basket and the same total.
- The Track Orders link's `id` query parameter equals the order-id segment of the current URL.

#### Notes

- The order ID is exposed in the URL path. Any party who learns the URL can read the order details by GETting `/rest/track-order/<id>` (observed in the network log). This is the well-known Juice Shop "View another user's shopping basket" / IDOR challenge surface (recorded as C-04, informational since it is intentional for the training app).
- Pricing format inconsistency: "Best Juice Shop Salesman Artwork 5000¤ 1 5000.00¤" — line price omits decimals, line total includes them (anomaly C-07).

## Action Timeline

| Step | Page | Action | Test Data | Observed Result | Evidence | Notes |
|---:|---|---|---|---|---|---|
| 1 | (none) | `browser_navigate("http://127.0.0.1:3000/#/login")` | — | `#/login` rendered. | `.playwright-mcp/page-2026-05-25T19-16-52-979Z.yml` | Setup. |
| 2 | `#/login` | `browser_evaluate(...)` to clear residual values; `browser_type("#email", "bender@juice-sh.op")`; `browser_type("#password", "OhG0dPlease1nsertLiquor!")`. | Bender seed creds | Fields populated; Login button enabled. | Inline tool output | Login form was pre-populated from the prior session; residuals cleared before typing. |
| 3 | `#/login` | `browser_click("#loginButton")` | — | `POST /rest/user/login → 200 OK`. URL changed to `#/search`. CTF challenge banner appeared: "You successfully solved a challenge: Login Bender". Basket badge shows `4`. JWT token saved to `localStorage["token"]`. | `.playwright-mcp/page-2026-05-25T19-17-14-993Z.yml` | Post-login redirect target is `#/search` (not `#/`); see C-02 cross-context observation. |
| 4 | `#/search` | `browser_click(button[aria-label="Show the shopping cart"])` | — | URL changed to `#/basket`. Heading "Your Basket (bender@juice-sh.op)". Four rows visible. Total `5058.469999999999¤`. Bonus points "505". Checkout button enabled. | `.playwright-mcp/page-2026-05-25T19-17-38-064Z.yml` | Header cart button is a real navigation to `#/basket`, not a modal/panel. Floating-point total surfaces here (C-01). |
| 5 | `#/basket` | `browser_click(button:has-text("Checkout"))` | — | URL changed to `#/address/select`. Table with one address row (Bender). Continue disabled. Continue's aria-label reads `"Proceed to payment selection"`. | `.playwright-mcp/page-2026-05-25T19-18-13-852Z.yml` | First step of checkout; aria-label is wrong (C-02). |
| 6 | `#/address/select` | Click the address radio (`mat-radio-button input`). | — | Radio became `checked`. Continue button became enabled. | `.playwright-mcp/page-2026-05-25T19-18-25-324Z.yml` | — |
| 7 | `#/address/select` | `browser_click(button[aria-label="Proceed to payment selection"])` | — | URL changed to `#/delivery-method` (NOT to a payment route, despite the aria-label). | `.playwright-mcp/page-2026-05-25T19-18-39-570Z.yml` | C-02 reproduced. |
| 8 | `#/delivery-method` | Snapshot the delivery options. | — | Three options enumerated: One Day Delivery 0.99¤/1d, Fast Delivery 0.50¤/3d, Standard Delivery 0.00¤/5d. Continue disabled. Continue's aria-label reads `"Proceed to delivery method selection"`. | Snapshot inline | C-02 again — wrong aria-label for the NEXT step. |
| 9 | `#/delivery-method` | Click the Standard Delivery radio. | Standard Delivery | Radio checked, Continue enabled. | `.playwright-mcp/page-2026-05-25T19-19-00-021Z.yml` | — |
| 10 | `#/delivery-method` | `browser_click(button[aria-label="Proceed to delivery method selection"])` | — | URL changed to `#/payment/shop`. | `.playwright-mcp/page-2026-05-25T19-19-09-366Z.yml` | C-02 reproduced again. |
| 11 | `#/payment/shop` | Snapshot the payment options. | — | One saved card row (Bender `************6208`, expiry `2/2081`). Wallet 0.00, Pay disabled (`5058.47¤`). "Add new card", "Add a coupon", "Other payment options" expanders. Continue disabled. | Snapshot inline | C-10 — collapsed Add-new-card expander exposes month/year options into accessibility tree. |
| 12 | `#/payment/shop` | Click the saved-card radio. | Saved card | Radio checked, Continue ("Proceed to review") enabled. | `.playwright-mcp/page-2026-05-25T19-19-31-900Z.yml` | This Continue button's aria-label IS correct ("Proceed to review"). |
| 13 | `#/payment/shop` | `browser_click(button[aria-label="Proceed to review"])` | — | URL changed to `#/order-summary`. | `.playwright-mcp/page-2026-05-25T19-19-44-677Z.yml` | — |
| 14 | `#/order-summary` | Snapshot the review screen. | — | Address panel, Payment Method panel reads `Card ending in 6208 / Card Holder" Bender`. Order Summary sub-table: Items 5058.47¤, Delivery 0.00¤, Promotion 0.00¤, Total 5058.47¤. Bonus points 505. "Complete your purchase" button enabled. | Snapshot inline | C-03 — stray double-quote in payment summary. |
| 15 | `#/order-summary` | Asked user via AskUserQuestion whether to submit. User selected "Submit — place the order". | User authorization | Proceeded to submit. | (interactive) | Stop-condition gate satisfied. |
| 16 | `#/order-summary` | `browser_click(button[aria-label="Complete your purchase"])` | — | `POST /rest/basket/3/checkout → 200 OK` followed by `GET /rest/track-order/130f-1a42625a87f16189 → 200`. URL changed to `#/order-completion/130f-1a42625a87f16189`. Heading "Thank you for your purchase!". Basket badge now `0`. | `.playwright-mcp/page-2026-05-25T19-20-42-372Z.yml` | Order placed. Confirmation rendered. |
| 17 | `#/order-completion/...` | Capture network and console. | — | Network shows `POST /rest/basket/3/checkout 200`, `GET /rest/track-order/<id> 200`, plus chatty `whoami` calls and mis-pluralized endpoints (`/api/Addresss`, `/api/Deliverys`, `/api/Cards`, `/api/Quantitys`). Console has one error from the residual `401` on `/rest/user/login` from the prior session (the carry-over of the predecessor login-validation L-05 finding). | Inline tool output | Endpoint mis-pluralization carries forward from anomaly B-06; recorded as C-05. |

## Observed Outcomes

- Authentication with the seed credential `bender@juice-sh.op` / `OhG0dPlease1nsertLiquor!` succeeds with HTTP 200 on `POST /rest/user/login`. A JWT is stored in `localStorage["token"]`.
- On successful login the app:
  - Redirects to `#/search` (not `#/`).
  - Shows a CTF-challenge banner ("Login Bender") that persists across every subsequent page until manually dismissed.
  - Surfaces the user's pre-seeded basket count in the header.
- The basket page is a dedicated route (`#/basket`), not a modal. It is the only authenticated view that leaks an unrounded floating-point total to the user.
- Checkout is a four-step pipeline: address selection → delivery method → payment selection → order summary. Each step has its own URL: `#/address/select`, `#/delivery-method`, `#/payment/shop`, `#/order-summary`. Each step's Continue button is disabled until a required selection is made.
- The "Continue" buttons on the address and delivery-method screens carry aria-labels that name the *current* step rather than the next one. Both buttons navigate to the next step correctly; the aria-labels mislead.
- The order-summary screen renders a small text-formatting bug in the payment method display: `Card Holder" Bender`.
- Order placement is mediated by `POST /rest/basket/<basket-id>/checkout`. The response is a 200 and the client navigates to `#/order-completion/<order-id>`.
- After order placement the basket is cleared (header badge `0`) and the user lands on a confirmation page that includes the order ID in the URL path, a Track Orders link with the same ID as a query parameter, a Tweet share intent that includes the full product list, and a Print button.
- The currency display has two inconsistencies: the basket page shows the unrounded total (`5058.469999999999¤`), and the order-completion line table mixes "5000¤" (no decimals) for the unit price with "5000.00¤" (with decimals) for the line total of the same item.
- Several backend endpoint names are misspelled / mis-pluralized: `/api/Addresss`, `/api/Deliverys`, `/api/Cards`, `/api/Quantitys`. This carries forward from anomaly B-06.
- The `/rest/user/whoami` endpoint is called 5+ times during a single checkout flow (chattiness observation).

## Anomalies and Risks

| ID | Type | Observation | Severity | Status | Recommendation |
|---|---|---|---|---|---|
| C-01 | Application Behavior | The basket page total displays `5058.469999999999¤` — a JavaScript floating-point sum that was not rounded for display. The same total renders as `5058.47¤` on every subsequent checkout screen and on the order completion page. | Low | Open / Needs Clarification | Round the basket total at the display layer (`toFixed(2)` or equivalent currency formatter). Confirm with product owner whether the basket page should match the rest of the checkout pipeline. |
| C-02 | Application Behavior (Accessibility / UX) | The Continue button on the Address Selection page has aria-label `"Proceed to payment selection"` but navigates to `#/delivery-method`. The Continue button on the Delivery Method page has aria-label `"Proceed to delivery method selection"` but navigates to `#/payment/shop`. The labels are off by one step in both cases. Screen-reader users will be told the wrong destination. | Medium | Open / Needs Clarification | Update both aria-labels to match the page they navigate TO. Suggested: address page Continue → `"Proceed to delivery method selection"`; delivery method page Continue → `"Proceed to payment selection"`. |
| C-03 | Application Behavior | The order-summary review page renders the payment method as `Card Holder" Bender` — an extra `"` character between "Holder" and the card-holder name. Reproduced via DOM read. | Low | Open / Needs Clarification | Find the string template responsible (likely an i18n entry or a Material list-item title with a leaked closing quote) and remove the stray character. Add a small regression test pinning the exact rendered text. |
| C-04 | Application Behavior (Security / IDOR) | The order ID appears in the URL path `#/order-completion/<id>` and the same id is the `id` query parameter on the "Track Orders" link. The order can be GETted at `/rest/track-order/<id>` without an additional ownership check. This is the known Juice Shop "View another user's shopping basket" / IDOR challenge surface. | Informational | Closed | Intentional CTF training surface; documented for awareness. Do not export this candidate test case to another product. |
| C-05 | Application Behavior | Several backend endpoint names are mis-pluralized: `/api/Addresss` (three s), `/api/Deliverys`, `/api/Cards`, `/api/Quantitys`. This carries forward from anomaly B-06 in the predecessor session. | Low | Open / Needs Clarification | Cosmetic API naming; renaming is a breaking change. Recorded for awareness only. |
| C-06 | Application Behavior (Privacy) | The Tweet share link on the order completion page is a Twitter Intent URL containing the full product list as URL-encoded text (`text=I just purchased%0a- Raspberry Juice...`). A user who clicks it would publicly share the contents of their order. | Low / Informational | Open | Acceptable for a CTF training app but worth flagging for any real shop. If the link is intended to share generic "I shopped at Juice Shop" copy rather than per-order detail, redact the product list from the intent text. |
| C-07 | Application Behavior | On the order completion page, the line for "Best Juice Shop Salesman Artwork" shows unit price `5000¤` (no decimals) and line total `5000.00¤` (with decimals). The other lines display 2 decimals consistently. | Low | Open / Needs Clarification | Format the unit price with the same precision as the line total. |
| C-08 | Application Behavior (Performance / Networking) | `/rest/user/whoami` was called five or more times across the single checkout flow. Likely each route change re-subscribes. Carries forward from B-09 (triple-fetch on reviews) as another instance of subscription churn in the SPA. | Low | Open / Needs Clarification | Cache `whoami` for the session lifetime, or move it to a single root-level effect. |
| C-09 | Application Behavior (UX) | The "Login Bender" challenge-solved banner persisted on every page from login through order completion until manually dismissed. The banner crowds the layout on every route and was visible during checkout review where attention should be on the order, not the CTF. | Low / Informational | Closed | Acceptable for a training app; documented for awareness. |
| C-10 | Application Behavior (Accessibility) | The collapsed "Add new card" expander on the payment page exposes month options 1–12 and year options 2080–2099 into the accessibility tree even though no card-entry form is visible. Screen-reader users navigating the form may encounter 32 unexpected option elements. | Low | Open / Needs Clarification | Either render the form contents only when the expander is open, or set `aria-hidden="true"` on the collapsed contents. |
| C-11 | Application Behavior (Navigation) | The post-login redirect lands the user on `#/search` (no `q`) rather than `#/`. This is consistent with the brand-button behavior recorded as B-02 in the prior anonymous-product-browsing session — both flows route to `#/search` instead of `#/`. | Informational | Open / Needs Clarification | If Q1 from the prior session resolves to "land on `#/`", this redirect target should be updated to match. Recorded here to surface the cross-feature consistency. |

## Candidate Test Cases

| Candidate ID | Title | Behavior Area | Priority | Suggested Type | Expected Observable Result | Rationale |
|---|---|---|---|---|---|---|
| TC-301 | Successful login redirects to `#/search` and surfaces basket badge | Authentication | High | BDD Spec | `POST /rest/user/login` returns 200 with a JWT; URL becomes `#/search`; header basket badge equals the user's seeded item count. | Locks the post-login navigation contract and the basket-badge wiring. |
| TC-302 | Basket page route and contents | Basket | High | BDD Spec | URL becomes `#/basket` when the shopping cart button is clicked; heading text contains the authenticated email. | Locks the basket-route contract. |
| TC-303 | Basket total displays floating-point sum without rounding | Basket / Display | High | BDD Spec | For bender's pre-seeded basket (4.99 + 49.99 + 5000 + 3.49), the basket-page total contains the literal substring `5058.46`. | Pins anomaly C-01 as "lock current behavior" pending product-owner decision. Failure would mean the basket page was fixed to round. |
| TC-304 | Address selection enables Continue | Checkout / Address | High | BDD Spec | With a saved address row, clicking the radio enables the Continue button (`disabled === false`). | Foundational selection contract. |
| TC-305 | Address Continue aria-label is wrong but navigates to delivery-method | Checkout / a11y / Navigation | Medium | BDD Spec | The Continue button on `#/address/select` has aria-label `"Proceed to payment selection"`. Clicking it navigates to `#/delivery-method`. | Pins anomaly C-02 as "lock current behavior". |
| TC-306 | Delivery options are 1-day / 3-day / 5-day | Checkout / Delivery | High | BDD Spec | The delivery-method table contains exactly three rows: One Day Delivery 0.99¤/1 day; Fast Delivery 0.50¤/3 days; Standard Delivery 0.00¤/5 days. | Locks the delivery-pricing contract. |
| TC-307 | Delivery Continue aria-label is wrong but navigates to payment | Checkout / a11y / Navigation | Medium | BDD Spec | The Continue button on `#/delivery-method` has aria-label `"Proceed to delivery method selection"`. Clicking it navigates to `#/payment/shop`. | Pins anomaly C-02 second instance. |
| TC-308 | Payment screen exposes saved card row, wallet section, and three expanders | Checkout / Payment | High | BDD Spec | On `#/payment/shop`, exactly one saved-card radio row is present (Bender `************6208` exp `2/2081`), plus a Wallet section with the current balance, plus three labelled expanders: "Add new card", "Add a coupon", "Other payment options". | Locks the payment-screen surface. |
| TC-309 | Payment Continue button aria-label is correct | Checkout / a11y | Medium | BDD Spec | The Continue button on `#/payment/shop` has aria-label `"Proceed to review"`. | Contrast with C-02; this label is correct and should be locked. |
| TC-310 | Order summary review screen content | Checkout / Review | High | BDD Spec | On `#/order-summary`, the page contains an Address panel matching the chosen address, a Payment Method panel that contains the substring `Card ending in 6208`, and an Order Summary sub-table with exactly four rows in this order: Items, Delivery, Promotion, Total Price, each with a 2-decimal currency value. | Locks the review-screen contract. |
| TC-311 | Order summary payment method shows stray quote | Checkout / Display | Medium | BDD Spec | The Payment Method panel on `#/order-summary` contains the literal substring `Card Holder" Bender` (with the stray double-quote). | Pins anomaly C-03 as "lock current behavior". |
| TC-312 | Order placement returns 200 and navigates to completion | Checkout / API + Navigation | High | BDD Spec | Clicking "Complete your purchase" causes exactly one `POST /rest/basket/<id>/checkout` request returning 200, and the URL becomes `#/order-completion/<hex>-<hex>`. | Pins the order-placement API contract. |
| TC-313 | Post-order basket badge is 0 | Checkout / Basket | High | BDD Spec | After order placement, the header basket badge reads `0`. | Cheap UX contract. |
| TC-314 | Order completion page contains track-orders link with matching id | Checkout / Completion | High | BDD Spec | After order placement, the "Track Orders" link's `href` ends with `?id=<order-id>` where `<order-id>` matches the path segment of the current URL. | Pins the order-id propagation. |
| TC-315 | Order completion line total has mixed decimal precision | Checkout / Display | Medium | BDD Spec | On `#/order-completion/...`, the "Best Juice Shop Salesman Artwork" row shows unit price `5000¤` and line total `5000.00¤` (mismatched precision). | Pins anomaly C-07. |
| TC-316 | Tweet share intent includes the product list | Checkout / Privacy | Low | Defect Investigation | The Tweet link `href` contains URL-encoded text that includes every purchased product name. | Surfaces C-06 for product-owner triage. Manual review until decided. |
| TC-317 | Whoami endpoint is called multiple times per checkout flow | Performance / Networking | Low | Defect Investigation | A single end-to-end checkout (login → basket → 4 checkout steps → place order) issues five or more `GET /rest/user/whoami` requests. | Pins anomaly C-08 as defect investigation; do not automate the exact count until intended budget is decided. |
| TC-318 | Collapsed Add-new-card expander exposes form options to the accessibility tree | Checkout / a11y | Medium | BDD Spec | While the "Add new card" expander is collapsed on `#/payment/shop`, the accessibility tree contains month options "1" through "12" and year options "2080" through "2099". | Pins anomaly C-10. |
| TC-319 | Post-login redirect target is `#/search` | Authentication / Navigation | Medium | BDD Spec | After a successful login from `#/login`, the URL becomes `#/search`. | Pins observation C-11; matches the brand-button cross-feature observation. |
| TC-320 | Order ID is reachable via track-order endpoint without ownership re-check | Security (IDOR) | Do Not Automate | Manual / Security Review | Out of scope here; intentional CTF surface. | Documented for awareness only; do not export to another product. |

## Candidate Page Models

Design observations only. No page object code is produced here.

### BasketPage

#### Actions

- Increment / decrement item quantity (per row).
- Delete an item (per row, trash icon).
- Click Checkout.
- Dismiss the persistent challenge banner.

#### Elements

- Heading "Your Basket (<email>)".
- Item rows with image, name, quantity controls, line price, delete button.
- Total Price element.
- Bonus Points hint.
- Checkout button.

#### Data Needs

- An authenticated user's basket. For tests, prefer adding items via API rather than UI so the basket is deterministic.

### AddressSelectPage

#### Actions

- Select an address radio.
- Click "Add New Address" (separate workflow).
- Continue.

#### Elements

- Heading "Select an address".
- Address row collection (one row per saved address).
- Add New Address button.
- Continue button (aria-label is wrong — C-02).

#### Data Needs

- At least one saved address on the test account.

### DeliveryMethodPage

#### Actions

- Select a delivery method radio.
- Back / Continue.

#### Elements

- Delivery Address panel.
- Delivery options table with three radio rows.
- Back / Continue buttons.

#### Data Needs

- A pre-selected address.

### PaymentSelectPage

#### Actions

- Select a saved-card radio.
- Expand "Add new card" / "Add a coupon" / "Other payment options".
- Use wallet (if balance > total).
- Back / Continue.

#### Elements

- Saved-cards table.
- Wallet panel with balance and Pay button.
- Three expanders.
- Helper text "You can review this order before it is finalized.".

#### Data Needs

- At least one saved card on the test account (or use the new-card flow).
- A wallet balance value (typically 0 for fresh tests).

### OrderSummaryPage

#### Actions

- Place the order ("Complete your purchase").
- (Likely) Back.

#### Elements

- Address panel.
- Payment Method panel.
- Read-only basket items table.
- Order Summary sub-table with four rows.
- Place-order button (aria-label `"Complete your purchase"`).
- Bonus Points hint.

#### Data Needs

- Completed address + delivery + payment selections.

### OrderCompletionPage

#### Actions

- Click Track Orders.
- Click Tweet.
- Click Print.

#### Elements

- Heading "Thank you for your purchase!".
- Track Orders link.
- Address panel.
- Tweet + Print buttons.
- Line items table.
- Nested totals table (Items, Delivery, Promotion, Total Price).
- Bonus Points hint (past tense).

#### Data Needs

- A successfully placed order to land here.
- The order id from the URL path.

## Candidate Data Needs

| Data Need | Example Value | Source | Required? | Notes |
|---|---|---|---|---|
| Authenticated browser session | JWT in `localStorage["token"]` after login | Test runner | Yes | All scenarios assume an authenticated user. |
| Seed user with a populated basket, saved address, and saved card | `bender@juice-sh.op` | Juice Shop seed | Yes | Reusable across all checkout tests. Document publicly in `expected_seed.json`. |
| Expected pre-seeded basket contents | 4 items totaling 5058.47¤ | Juice Shop seed | Yes (for TC-303, TC-310, TC-313) | Heavily seed-coupled — capture in a fixture. |
| Expected pre-seeded address | Bender / Robot Arms Apts 42 / Planet Earth | Juice Shop seed | Yes (for TC-304+) | — |
| Expected pre-seeded card | `************6208`, expiry `2/2081` | Juice Shop seed | Yes (for TC-308, TC-310) | — |
| Order ID format | `<hex>-<hex>` (e.g., `130f-1a42625a87f16189`) | Server | Yes (for TC-312, TC-314) | Use a regex assertion, not a literal id. |

## Open Questions

- **Q1** — Should the basket-page total be rounded to 2 decimals like every other view? (C-01)
- **Q2** — Should the Address and Delivery Continue buttons' aria-labels name the next step instead of the current step? (C-02)
- **Q3** — Is the `Card Holder" Bender` rendering intentional or a string-template bug? (C-03)
- **Q4** — Should the Tweet share intent include per-product detail or generic copy? (C-06)
- **Q5** — Should unit prices on the order-completion line table use 2-decimal precision consistently? (C-07)
- **Q6** — What is the intended `whoami` call budget per checkout flow? (C-08)
- **Q7** — Should the collapsed Add-new-card expander hide its option elements from the accessibility tree? (C-10)
- **Q8** — Cross-feature consistency: should the post-login redirect land on `#/` rather than `#/search`, and should the brand button (per prior session B-02) do the same? (C-11 + B-02)
- **Q9** — Are decimal rendering inconsistencies (C-01, C-07) symptoms of a missing currency formatter that should be introduced project-wide?

## Tooling Notes

- **T-01.** No new tooling friction encountered this session. The mat-paginator touch-target trap from the predecessor session did not appear in any checkout view.
- **T-02.** The mat-radio click pattern works cleanly via `browser_click` on the underlying `input` element directly; no JavaScript fallback needed (in contrast with the mat-select touch-target from the prior session).
- **T-03.** When clicking an authoritative button by aria-label, the aria-label may not match the page's purpose (anomaly C-02). The cleaner locator strategy is by visible text ("Continue") and asserting the URL change separately.
- **T-04.** `browser_evaluate(() => localStorage.getItem("token"))` is a reliable post-login signal. Reading the token preview (not the full JWT) keeps the report safe from logging credentials.

## Recommended Next Step

This session is sufficient for handoff. It covers six pages, a complete numbered Action Timeline, observed outcomes, eleven classified anomalies (none tooling, all application), twenty candidate test cases with observable expected results, six candidate page models, candidate data needs, and nine open questions.

1. Decide Q1–Q9 with product owner. Q1 / Q5 / Q9 are all related to currency rendering and should be decided together. Q8 should be decided in tandem with the prior session's Q1 (brand button) to avoid post-login navigation drift.

2. Hand off the High-priority subset to the `exploratory-to-bdd` skill via `/generate-bdd checkout-workflow`. The High-priority candidates are TC-301, TC-302, TC-303, TC-304, TC-306, TC-308, TC-310, TC-312, TC-313, TC-314. Add TC-305 / TC-307 / TC-309 (a11y aria-label set) as a paired group after Q2 is decided. Add TC-311 / TC-315 / TC-318 (display lock-current group) after Q3 / Q5 / Q7 are decided.

3. Plan separate bounded sessions for the surfaces deliberately not exercised here:
   - `add-to-basket-authenticated` — exercise the Add-to-Basket affordance on product cards for a logged-in user (resolves the recon TC-010 question).
   - `add-new-address` — exercise `#/address/saved` and the address form.
   - `add-new-card` — exercise the card-entry form (will inform Q7 / C-10).
   - `coupon-redemption` — exercise the "Add a coupon" expander (and the Score Board has a related challenge).
   - `wallet-top-up-and-pay` — exercise the wallet flow (currently disabled because balance is 0).
   - `track-orders` — exercise `#/track-result/new?id=<order-id>`. This will also empirically test the IDOR surface noted in C-04 without exporting that as a test case for non-CTF apps.

4. Before automating, verify on a freshly re-seeded environment that bender's basket / address / card remain identical. If the seed drifts, every assertion that depends on `5058.47¤`, `************6208`, or the four-item basket will need to be re-baselined.
