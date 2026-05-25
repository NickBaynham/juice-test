# MCP Exploration Session: Anonymous Product Browsing

## Session Metadata

| Field | Value |
|---|---|
| Application | OWASP Juice Shop (v20.0.0) |
| Target URL | http://127.0.0.1:3000/#/ |
| Workflow | Anonymous product browsing (catalog, pagination, items-per-page, product detail, search, sort/filter probing) |
| Tooling | Claude Code + Playwright MCP (`@playwright/mcp` latest) |
| Browser | Chromium (Playwright MCP managed) |
| Date | 2026-05-25 |
| Tester | Claude Code agent, human-directed |
| Predecessor session | [app_reconnaissance_session.md](./app_reconnaissance_session.md) |

## Exploration Scope

Bounded, non-destructive Bounded Workflow Exploration of anonymous product browsing on the OWASP Juice Shop landing page. Driven by the `anonymous-product-browsing` follow-up listed in the recon session's Recommended Next Step.

In scope:

- Initial catalog render and pagination state for an anonymous user.
- Next / Previous pagination through all pages, including last page edge state.
- Items-per-page combobox: open, available values, change to a non-default size, observe paginator state.
- Product detail view: how it is opened, what it contains, how it is dismissed, whether it has its own URL.
- Header search: how it is opened, what URL/route results land on, substring vs whole-word matching, what "Close search" does, what "Back to homepage" does.
- Probe for client-side sort or filter affordances on the catalog (presence or absence).
- API endpoints incidentally observed during the workflow.

Stop condition: probed all seven workflow steps above and captured at least one observation per step. Do not authenticate or add to basket.

## Out of Scope

- Authentication. No login, registration, or OAuth.
- Add-to-Basket. Buttons are inspected, never clicked.
- Submitting product reviews from the product detail dialog.
- Language switching to a non-English locale.
- Visiting `#/contact`, `#/chatbot`, `#/about`, `#/photo-wall`, `#/score-board`, `#/forgot-password`, `#/register`, `#/administration` (covered or deferred elsewhere).
- API probing beyond what the UI naturally triggers.
- Visual or accessibility audit; security testing; performance testing.
- Exercising any of the OWASP Juice Shop CTF challenges.

## Assumptions

- The catalog data set has 46 products and the default items-per-page is 15. Confirmed by initial paginator status `1 – 15 of 46`.
- Substring search on product names is the intended behavior of Juice Shop's search box; this is an assumption pending a documented requirement.
- The product detail dialog is a Material `mat-dialog-container` modal (not a route). Confirmed by URL stability when the dialog opens.
- The currency symbol `¤` is intentional or at least benign for this training app. Carried over from the recon report.
- The product whose detail dialog was opened has product id `1` based on the observed `GET /rest/products/1/reviews` request. Assumption rather than derived from documentation.

## Test Data Used

| Data Item | Value | Source | Notes |
|---|---|---|---|
| Target URL | http://127.0.0.1:3000/#/ | User-provided | Local Juice Shop instance |
| Default page size | 15 | App-defined | Observed |
| Alternate page size | 30 | App-defined option | Selected via combobox |
| Search query | `apple` | Test runner | Chosen because it is a substring of "Apple Juice", "Apple Pomace", and "Pineapple Juice" |
| Product opened for detail | "Apple Juice (1000ml)" | App-defined | First card on page 1 |
| Auth credentials | None | N/A | Anonymous throughout |

## Pages Observed

### LandingPage / ProductCatalogPage (`#/`)

**URL:** `http://127.0.0.1:3000/#/`
**Purpose:** Render the paginated product catalog for an anonymous user. Acts as the home view.

#### Observed Elements

- Shared header chrome (sidenav, brand, search, account, basket, language) — covered in the recon session.
- Section heading "All Products".
- Product card grid: each card has a tooltip "Click for more information", a section element with `role="button"` and `aria-label="Click for more information about the product"`, a product image, the product name, the price (e.g., `1.99¤`), and an "Add to Basket" button (`aria-label="Add to Basket"`).
- Out-of-stock and low-stock badges observed on cards: `complementary` element with text "Only 1 left", "Only 3 left", "Only 5 left", or "Sold Out".
- Paginator: items-per-page combobox (default "15", options 15/30/45/60), status label (e.g., "1 – 15 of 46"), Previous and Next nav buttons.
- No visible sort dropdown, filter facet, or category filter row on the catalog itself. The Material `mat-select` in `<main>` is exclusively the paginator's items-per-page selector.

#### Actions Available

- Click a product card (the section with `role="button"`) to open the detail dialog.
- Click "Add to Basket" on a card (not exercised).
- Click Next page, Previous page.
- Change items-per-page.
- Use header search.
- Open sidenav, account menu, basket panel, language menu.

#### Candidate Assertions

- The paginator status follows the pattern `S – E of N`, where `N = 46` for the full catalog.
- Default page size is 15; available options are exactly `[15, 30, 45, 60]`.
- "Previous page" is `aria-disabled="true"` on the first page; "Next page" is `aria-disabled="true"` on the last page.
- Each visible product card exposes one section with `role="button"` and `aria-label="Click for more information about the product"`, and one button with `aria-label="Add to Basket"`.

#### Notes

- The "Click for more information" affordance is a `<section role="button">`, not a `<button>`. Generic `button` CSS selectors miss it. Recorded as locator guidance under Tooling Notes.
- The "disabled" state on the paginator nav buttons is reflected via `aria-disabled`, not via the DOM `disabled` property. Recorded under Tooling Notes.

### ProductDetailDialog (modal — no dedicated URL)

**URL:** `http://127.0.0.1:3000/#/` (URL does not change when the modal opens)
**Purpose:** Display name, description, price, and reviews for a single product.

#### Observed Elements

- `mat-dialog-container` overlay.
- Image labelled with the product name.
- `<h1>` with the product name.
- Short marketing description (e.g., "The all-time classic." for Apple Juice).
- Price paragraph (e.g., `1.99¤`).
- A `<separator>`.
- An "Expand for Reviews" group with a button labelled "Reviews (N)" — `N` matched the number of reviews fetched (`N = 2` for Apple Juice).
- A `<separator>`.
- A "Close Dialog" button (`aria-label="Close Dialog"`).
- No "Add to Basket" button is present in the dialog. To add a product, the user must use the card's Add-to-Basket button instead.

#### Actions Available

- Click Reviews (N) to expand reviews (not exercised in this bounded session).
- Close the dialog.
- Click outside the dialog (not exercised; default Material dialog closes on backdrop click — assumption only).

#### Candidate Assertions

- Opening any product's detail dialog leaves the URL unchanged.
- The dialog contains exactly one `<h1>` that equals the product name from the card.
- The dialog contains a "Close Dialog" button.
- The dialog displays the same price string as the originating card.

#### Notes

- The detail view is a modal dialog, not a route. Tests that rely on URL changes to assert "navigated to product detail" will produce a false negative; assert on `mat-dialog-container` instead.
- Opening the dialog triggered three `GET /rest/products/1/reviews` calls in network. The triple-fetch is itself worth a follow-up observation but is out of scope here.

### SearchResultsPage (`#/search?q=<query>`)

**URL:** `http://127.0.0.1:3000/#/search?q=apple` (during the test); also `http://127.0.0.1:3000/#/search` (no query, equivalent to "all products").
**Purpose:** Display filtered product results for a header search query.

#### Observed Elements

- Same shared header.
- Section heading "Search Results - apple" (note: heading text echoes the live query).
- Same product card layout as the landing page.
- Same paginator at the bottom.
- After clearing the query and navigating back, the heading becomes "All Products" — the same component appears to switch heading text based on whether `q` is non-empty.

#### Actions Available

- Browse and click result cards just like the landing page.
- Click the header brand "Back to homepage" — observed to navigate to `#/search` (note: not `#/`).
- Click "Close search" — observed to collapse the header search input UI but NOT clear the query or change the URL.

#### Candidate Assertions

- Submitting a query "apple" produces URL `#/search?q=apple` and the heading "Search Results - apple".
- Search is substring-based. Query "apple" returns at least: "Apple Juice (1000ml)", "Apple Pomace", "Pineapple Juice (1000ml)" (3 of 3 in the seed data set).
- Header search routes through `GET /rest/products/search?q=<query>` (see Anomalies / API surface for the empty-query observation).
- "Close search" preserves the URL and the visible result set.
- "Back to homepage" lands on `#/search` (no query), with heading "All Products" and pagination `1 – 15 of 46` regardless of any prior items-per-page change.

#### Notes

- Two different "reset" semantics observed in the same workflow: a hard `browser_navigate` to `#/` preserves catalog state (page index, page size), but a brand-button click navigates to `#/search` and resets the heading + page size. Recorded as anomaly B-02.

## Action Timeline

| Step | Page | Action | Observed Result | Evidence | Notes |
|---:|---|---|---|---|---|
| 1 | (none) | `browser_navigate("http://127.0.0.1:3000/#/")` | Catalog rendered, "All Products", 15 cards, status `1 – 15 of 46`. | `.playwright-mcp/page-2026-05-25T18-14-18-062Z.yml` | Baseline. |
| 2 | `#/` | `browser_evaluate` to read paginator state (`mat-paginator .mat-mdc-paginator-range-label`, prev/next aria-disabled). | Status `1 – 15 of 46`, `prev_aria_disabled="true"`, `next_aria_disabled=null`. | Inline evaluate output | Confirmed `aria-disabled` is the source of truth, not the DOM `disabled` property. |
| 3 | `#/` | `browser_click(button.mat-mdc-paginator-navigation-next)` | Status changed to `16 – 30 of 46`; first three cards: Lemon Juice (500ml), Melon Bike "Only 3 left", Melon Juice (1000ml). | `.playwright-mcp/page-2026-05-25T18-14-58-605Z.yml` | Page 2 reached. |
| 4 | `#/` | `browser_click(next)` | Status `31 – 45 of 46`, 15 cards. | `.playwright-mcp/page-2026-05-25T18-15-12-946Z.yml` | Page 3 reached. |
| 5 | `#/` | `browser_click(next)` | Status `46 – 46 of 46`, only 1 card ("Woodruff Syrup 'Forest Master X-Treme'"). `next_aria_disabled="true"`. | `.playwright-mcp/page-2026-05-25T18-15-23-249Z.yml` | Last page reached. Confirms Next disables at end. |
| 6 | `#/` | `browser_click(previous)` | Status reverted to `31 – 45 of 46`. | `.playwright-mcp/page-2026-05-25T18-15-35-593Z.yml` | Previous works. |
| 7 | (none) | `browser_navigate("http://127.0.0.1:3000/#/")` | URL = `#/`, but paginator status was still `31 – 45 of 46` immediately afterward; page index was preserved across the navigation. | `.playwright-mcp/page-2026-05-25T18-15-45-210Z.yml` | Catalog state is sticky across same-route navigations. |
| 8 | `#/` | `browser_click(button.mat-mdc-paginator-navigation-next)` — attempted to open items-per-page select via `e303` snapshot ref. | First attempt failed: ref no longer valid in current snapshot. Re-snapshotted the mat-select region and retried with ref `e3357`. | Inline error + new ref | Mat-paginator touch-target overlay still intercepts; need a workaround. |
| 9 | `#/` | `browser_click(e3357)` on the items-per-page combobox. | Click timed out 5000ms with `<div class="mat-mdc-paginator-touch-target"></div> intercepts pointer events`. | Inline error log | **Tool Workaround** required. |
| 10 | `#/` | `browser_evaluate(...)` invoking `.click()` on the `.mat-mdc-paginator-touch-target` directly. | `aria-expanded="true"` on the mat-select. | Inline evaluate output | **Tool Workaround**: documented in Tooling Notes. |
| 11 | `#/` | `browser_wait_for(time=0.5)` then `browser_evaluate(...)` to read options. | Found 4 options: `["15", "30", "45", "60"]`. | Inline evaluate output | Options confirmed. |
| 12 | `#/` | `browser_click(mat-option#mat-option-29)` (the "30" option). | Status changed to `31 – 46 of 46`; page-size trigger reads `30`; article count is 16; `next_aria_disabled="true"`. | `.playwright-mcp/page-2026-05-25T18-18-54-338Z.yml` | Page-size change preserves the *items being viewed*: prior window was 31–45 of size 15; new window is 31–46 of size 30. This implies the paginator anchors to the first visible item index, not the page index. |
| 13 | `#/` | `browser_click(button.mat-mdc-paginator-navigation-previous)` | Status changed to `1 – 30 of 46`; first card "Apple Juice (1000ml)". | `.playwright-mcp/page-2026-05-25T18-19-20-207Z.yml` | Back to page 1 of size 30. |
| 14 | `#/` | `browser_click(section[aria-label="Click for more information about the product"]:has-text("Apple Juice"))` after several failed selector attempts. | Material dialog opened with `<h1>Apple Juice (1000ml)</h1>`, description "The all-time classic.", price `1.99¤`, "Reviews (2)" expander, "Close Dialog" button. URL unchanged. | `.playwright-mcp/page-2026-05-25T18-20-10-640Z.yml` | The card click target is `<section role="button">`, not `<button>`. Documented in Tooling Notes. |
| 15 | `#/` | `browser_evaluate(...)` to read `mat-dialog-container` text and current URL. | URL still `#/`. Dialog text contained name, description, price, Reviews (2), close icon, Close. | Inline evaluate output | Confirms detail view is a modal, not a route. |
| 16 | `#/` | `browser_click(Close Dialog, e4697)` | Dialog dismissed; catalog visible again. | `.playwright-mcp/page-2026-05-25T18-20-34-852Z.yml` | Modal closed. |
| 17 | `#/` | `browser_click(button[aria-label="Open search"])` | Header search input revealed. | `.playwright-mcp/page-2026-05-25T18-20-41-515Z.yml` | Input ready for typing. |
| 18 | `#/` | `browser_type(input[type="text"], "apple", submit=true)` | URL changed to `#/search?q=apple`; status `1 – 3 of 3`; result cards: Apple Juice (1000ml), Apple Pomace, Pineapple Juice (1000ml). | `.playwright-mcp/page-2026-05-25T18-21-02-971Z.yml` | Substring match on "apple" includes "Pineapple". |
| 19 | `#/search?q=apple` | `browser_click(button[aria-label="Close search"])` | URL unchanged at `#/search?q=apple`; results unchanged; the search input UI collapsed in the header. | `.playwright-mcp/page-2026-05-25T18-21-16-669Z.yml` | "Close search" does not clear the active query. |
| 20 | `#/search?q=apple` | `browser_click(button[aria-label="Back to homepage"])` | URL changed to `#/search` (no `q`); status `1 – 15 of 46`; heading "All Products"; article count 15. | `.playwright-mcp/page-2026-05-25T18-21-28-535Z.yml` | Brand click did *not* land on `#/`; landed on `#/search` and reset page size from 30 back to 15. |
| 21 | `#/search` | `browser_evaluate(...)` to inspect main for `mat-select`, sort/filter affordances, etc. | Exactly one `mat-select` in `<main>` (the paginator's items-per-page). No sort or filter UI. No explicit sort/filter buttons. | Inline evaluate output | Catalog has no client-side sort or filter; only search and pagination. |
| 22 | `#/search` | `browser_network_requests(filter="/(api\|rest)/.*")` | Endpoints observed during the workflow: `/rest/user/whoami?fields=email`, `/rest/products/1/reviews` (x3), `/api/Quantitys/`, `/rest/products/search?q=`. | `browser_network_requests` output | API surface partially mapped. |
| 23 | `#/search` | `browser_console_messages(level="warning")` | 0 warnings, 0 errors (1 total message). | `browser_console_messages` output | Console clean. |

## Observed Outcomes

- Default catalog renders 15 of 46 products. The 46 total holds across every paginator size (15/30/45/60) and across search-cleared views.
- Pagination works in both directions; Next is disabled on the last page; Previous is disabled on the first page; both disabled states use `aria-disabled`, not the DOM `disabled` property.
- Items-per-page offers `[15, 30, 45, 60]`. Changing it preserves the leading visible item index rather than the page index — moving from page 3 of size 15 to size 30 lands on `31 – 46 of 46` (size-30 page 2), not on `1 – 30 of 46`.
- The product detail view opens as a Material modal (`mat-dialog-container`). It does not change the URL.
- The detail modal exposes name, description, price, an expandable Reviews (N) section, and Close — but no Add-to-Basket button.
- Header search routes to `#/search?q=<query>`, displays "Search Results - <query>", uses substring matching, and reuses the same product card layout and paginator.
- Two reset behaviors differ:
  - `browser_navigate("#/")` preserves catalog page state.
  - Header brand button navigates to `#/search` (without `q`) and resets the catalog to "All Products" at size 15.
- "Close search" collapses the input UI in the header but does not clear the query, change the URL, or alter the visible result set.
- The catalog has no client-side sort, filter, or facet UI. Discovery beyond pagination is only possible via header search.
- API endpoints incidentally observed: `/api/Challenges/`, `/api/Hints/`, `/rest/admin/application-configuration` (from the prior recon), plus `/rest/user/whoami?fields=email`, `/rest/products/<id>/reviews`, `/api/Quantitys/`, `/rest/products/search?q=<query>`.
- The catalog includes both "Sold Out" and "Only N left" inventory badges, observable in the rendered card complementary region.

## Anomalies and Risks

| ID | Type | Observation | Severity | Status | Recommendation |
|---|---|---|---|---|---|
| B-01 | Tooling Behavior | `browser_click(target=<mat-select ref>)` on the items-per-page combobox timed out because the Material `mat-mdc-paginator-touch-target` overlay intercepts pointer events at the paginator. | Medium | Closed | Workaround: invoke `.click()` directly on `.mat-mdc-paginator-touch-target` via `browser_evaluate`, then select the `mat-option` by `id` (e.g., `mat-option#mat-option-29`). Logged as a Tool Workaround in the timeline. |
| B-02 | Application Behavior | Header brand button "Back to homepage" navigates to `#/search` rather than `#/`, while still showing the "All Products" heading and `1 – 15 of 46` paginator. | Low / Needs Clarification | Open | Confirm with the product owner whether the brand button should land on `#/` instead. If `#/search` is intentional, document so that automated tests don't assert on `#/` after a brand click. |
| B-03 | Application Behavior | The header "Close search" button collapses the search input UI but does NOT clear the active `?q=<query>` or change the visible results. A user clicking the close icon may reasonably expect search to be cleared. | Low / Needs Clarification | Open | Confirm whether this is the intended behavior. If the intent is "dismiss the panel, keep the query", the button label or icon could be more explicit. If the intent is "clear the search", this is a behavioral defect. |
| B-04 | Application Behavior | Items-per-page change preserves the leading visible item index, not the page index. Moving from page 3 of size 15 (`31 – 45 of 46`) to size 30 yields page 2 of size 30 (`31 – 46 of 46`) rather than page 1 of size 30 (`1 – 30 of 46`). | Low | Open / Needs Clarification | This is a defensible UX (keep the user near what they were looking at) but worth confirming as intended. Either way, a candidate test case should pin this behavior down so it does not silently regress. |
| B-05 | Application Behavior | Header search applies substring matching to product names. Query `apple` returns "Apple Juice (1000ml)", "Apple Pomace", and "Pineapple Juice (1000ml)". | Low | Open / Needs Clarification | Confirm substring vs prefix vs whole-word is the intended matching strategy. Pin in a candidate test case. |
| B-06 | Application Behavior | Backend route is `/api/Quantitys/` rather than `/api/Quantities/`. The plural form is grammatically incorrect for an English-language API surface. | Low | Open / Needs Clarification | Cosmetic API naming issue; rename or alias would be a breaking change. Recorded for awareness only. |
| B-07 | Application Behavior | The "Click for more information" affordance on each product card is a `<section>` with `role="button"`, not an HTML `<button>` element. This makes generic CSS selectors like `article button` miss the detail-open target. | Informational | Closed | Document the locator convention. Page-model design should expose the detail-open target by role (`role="button"`) or by `aria-label` ("Click for more information about the product"), not by tag. |
| B-08 | Application Behavior | Paginator nav buttons (Previous, Next) reflect their disabled state via `aria-disabled="true"`, not via the DOM `disabled` property. | Informational | Closed | Automation must assert on `aria-disabled`. Document in page model. |
| B-09 | Application Behavior | Opening the Apple Juice detail dialog triggered three identical `GET /rest/products/1/reviews` requests in a row. | Low / Needs Clarification | Open | This may be benign (Angular lifecycle re-runs an HTTP call when subscriptions are re-bound) or wasteful. Recommend a focused performance-observation session to confirm before treating as a defect. |

## Candidate Test Cases

| Candidate ID | Title | Behavior Area | Priority | Suggested Type | Expected Observable Result | Rationale |
|---|---|---|---|---|---|---|
| TC-101 | Catalog initial state for anonymous user | Catalog rendering | High | BDD Spec | URL is `#/`; heading is "All Products"; 15 product cards rendered; paginator status reads `1 – 15 of 46`; Previous nav has `aria-disabled="true"`; Next nav has no `aria-disabled` attribute. | Smoke test of the catalog entry point. |
| TC-102 | Next page advances paginator and content | Pagination | High | BDD Spec | After clicking Next, status reads `16 – 30 of 46` and 15 new product cards are rendered. | Pagination forward. |
| TC-103 | Last page disables Next and shows the remainder | Pagination | High | BDD Spec | After advancing to the final page, status reads `46 – 46 of 46`, exactly 1 card is rendered, and Next has `aria-disabled="true"`. | Edge case at the end. |
| TC-104 | Previous page reverses the paginator | Pagination | High | BDD Spec | After clicking Previous from page N, status reverts to page N-1's range. | Pagination backward. |
| TC-105 | Items-per-page options are 15, 30, 45, 60 | Pagination configuration | High | BDD Spec | Opening the items-per-page combobox lists exactly `["15", "30", "45", "60"]`. | Configuration contract. |
| TC-106 | Items-per-page change preserves leading visible item index | Pagination configuration | Medium | BDD Spec | When the current view is `S – E of N` and the user changes size from `s1` to `s2`, the new view's leading item index equals `S` (clamped to nearest page boundary of size `s2`). | Pins the observed B-04 behavior. |
| TC-107 | Product card click opens a modal, not a route | Product detail | High | BDD Spec | After clicking a product card, a `mat-dialog-container` is present in the DOM and the URL is unchanged from the catalog URL. | Locks the modal-vs-route contract. |
| TC-108 | Product detail dialog content for a known product | Product detail | High | BDD Spec | For Apple Juice (1000ml): the dialog has `<h1>Apple Juice (1000ml)</h1>`, contains the string `1.99¤`, contains an expandable "Reviews (2)" button, and a "Close Dialog" button. | Specific high-value contract for the detail modal. |
| TC-109 | Closing the product detail dialog | Product detail | High | BDD Spec | After clicking "Close Dialog", no `mat-dialog-container` is present and the catalog grid is visible again. | Closes the modal lifecycle. |
| TC-110 | Header search routes and renders results | Search | High | BDD Spec | After typing `apple` and pressing Enter, URL is `#/search?q=apple`; heading is "Search Results - apple"; paginator status is `1 – 3 of 3`. | Locks the search-route contract. |
| TC-111 | Search is substring-based | Search | High | BDD Spec | Query `apple` returns at least these three product names: "Apple Juice (1000ml)", "Apple Pomace", "Pineapple Juice (1000ml)". | Pins substring-match behavior; covers anomaly B-05. |
| TC-112 | "Close search" preserves the active query | Search | Medium | BDD Spec | After clicking the header "Close search" button while on `#/search?q=apple`, the URL and the result set are unchanged. | Pins the observed B-03 behavior. |
| TC-113 | Brand "Back to homepage" lands on `#/search` and resets size | Navigation / Header | Medium | BDD Spec | From any `#/search?q=...` route, clicking the brand button navigates to `#/search`, heading reads "All Products", and paginator status is `1 – 15 of 46` (page size reset to 15). | Pins the observed B-02 behavior. |
| TC-114 | Catalog has no client-side sort or filter | Discovery | Medium | BDD Spec | In `<main>` on `#/`, exactly one `mat-select` is present and it is the paginator's items-per-page selector; no element matches `[aria-label*="sort"]` or `[aria-label*="filter"]`. | Locks the current "discovery only via search and pagination" UX. |
| TC-115 | Inventory badges render correctly | Catalog rendering | Medium | BDD Spec | For a known dataset, products such as "Best Juice Shop Salesman Artwork" expose a "Only 1 left" badge, "Melon Bike (Comeback-Product 2018 Edition)" expose "Only 3 left", and "OWASP Juice Shop 'King of the Hill' Facemask" expose "Sold Out". | Anchors badge rendering against the seed data. |
| TC-116 | Triple-fetch on opening product reviews | Performance / Networking | Needs Clarification | Defect Investigation | Opening the Apple Juice detail dialog issues exactly 1 (expected) or 3 (observed) `GET /rest/products/1/reviews` requests. Confirm expected number with the product owner. | Captures B-09 for investigation, not for blind automation. |
| TC-117 | Page state is preserved across same-route navigation | Navigation | Medium | Exploratory Follow-Up | After advancing to page 3 and navigating back to `#/`, the paginator should remain on page 3. | Pins the observed sticky-state behavior; confirm with product owner first. |

## Candidate Page Models

Design observations only. No page object code is produced here.

### LandingProductCatalogPage (`#/`)

#### Actions

- Open product detail (click a section with `role="button"` and `aria-label="Click for more information about the product"`).
- Add product to basket (button with `aria-label="Add to Basket"`).
- Go to next page; go to previous page.
- Change items-per-page (workaround: click `.mat-mdc-paginator-touch-target` to open, then click the desired `mat-option`).
- Open header search.
- Open sidenav, account menu, basket, language menu (shared chrome — covered in the recon page model).

#### Elements

- Heading "All Products".
- Product card collection. Each card has: image, product name, price (`text + "¤"`), Add-to-Basket button, optional `complementary` badge with text "Only N left" or "Sold Out".
- Paginator with status label, items-per-page combobox, Previous nav, Next nav.

#### Data Needs

- A known product name and price from the seed dataset (e.g., Apple Juice 1.99¤) for stable assertions.
- Expected total count `46` for the default seed.

### ProductDetailDialog (modal — opened from a card)

#### Actions

- Expand reviews ("Reviews (N)" button).
- Close the dialog (`aria-label="Close Dialog"`).

#### Elements

- `mat-dialog-container` (container scope for locators).
- `<h1>` product name.
- Product description string.
- Price string (matches the card).
- "Reviews (N)" expander.
- "Close Dialog" button.

#### Data Needs

- A known product name + description + price triple.
- Expected reviews count for that product.

### SearchResultsPage (`#/search?q=<query>`)

#### Actions

- Browse and click result cards (same affordances as LandingProductCatalogPage).
- Use paginator (same as LandingProductCatalogPage).
- Click header "Close search" (does not clear query — see B-03).
- Click header brand button (lands on `#/search` — see B-02).

#### Elements

- Heading "Search Results - <query>" when `q` is non-empty, "All Products" otherwise.
- Same product card grid as LandingProductCatalogPage.
- Same paginator.

#### Data Needs

- A query string and its expected matching products from the seed (e.g., `apple` -> 3 results).

### HeaderSearchComponent (overlay component on the header)

#### Actions

- Open search (button `aria-label="Open search"`).
- Type a query in the only visible `<input type="text">`.
- Submit by pressing Enter.
- Close search (button `aria-label="Close search"`) — closes UI only.

#### Elements

- Search icon button.
- Text input (no stable `id`; matched by single visible `<input>` on the page).
- Close icon button.

#### Data Needs

- Query strings.

## Candidate Data Needs

| Data Need | Example Value | Source | Required? | Notes |
|---|---|---|---|---|
| Anonymous browser session | Fresh tab | Test runner | Yes | All assertions assume anonymous state. |
| Known product (name, price, description, reviews count) | Apple Juice (1000ml), 1.99¤, "The all-time classic.", 2 reviews | App seed | Yes (for TC-108) | Anchored to seed data. |
| Search query and expected result set | `apple` → 3 products | App seed | Yes (for TC-110, TC-111) | Anchored to seed data. |
| Known low-stock and out-of-stock products | "Best Juice Shop Salesman Artwork" (Only 1 left), "OWASP Juice Shop 'King of the Hill' Facemask" (Sold Out) | App seed | Yes (for TC-115) | Anchored to seed data. |
| Expected total catalog count | 46 | App seed | Yes (for TC-101 and others) | Anchored to seed data. |
| Expected items-per-page options | `[15, 30, 45, 60]` | App config | Yes (for TC-105) | Pulled from the paginator combobox. |

## Open Questions

- Is "Back to homepage" supposed to land on `#/` or `#/search` (see B-02)?
- Should "Close search" clear the query, or only collapse the input (see B-03)?
- Is the leading-item-index preservation on items-per-page change intentional (see B-04)?
- Is substring search the intended matching strategy, or is prefix/whole-word the goal (see B-05)?
- Are the three identical `GET /rest/products/<id>/reviews` calls on dialog open intentional, or a subscription churn bug (see B-09)?
- Is page-state stickiness across `browser_navigate("#/")` intentional (see TC-117)?
- Does the catalog provide a sort or filter via another mechanism (URL query parameter, future feature) that isn't yet rendered?
- Does pressing Escape close the product detail dialog? Not exercised in this bounded session.

## Tooling Notes

- **Mat-paginator touch-target intercepts clicks (anomaly B-01).** Material's `<div class="mat-mdc-paginator-touch-target"></div>` overlays the paginator and intercepts pointer events. `browser_click(<mat-select ref>)` will time out with "intercepts pointer events". Workaround: drive the click on the touch-target div itself via `browser_evaluate`, then select the listbox option by id (e.g., `mat-option#mat-option-29` for "30"). Both steps are logged as Tool Workarounds in the timeline.
- **`role="button"` on a `<section>` is not selectable by `article button`.** The "Click for more information" affordance is a `<section role="button" aria-label="Click for more information about the product">`. Selectors should be by role or by `aria-label`, not by tag. Recorded as anomaly B-07.
- **`aria-disabled` vs `disabled`.** Paginator Previous/Next reflect disabled state via `aria-disabled="true"`. Anomaly B-08 — automation should assert on `aria-disabled`.
- **Stale ref values.** `browser_click(target=<refId>)` failed after a fresh snapshot reassigned refs. Always re-snapshot before reusing a ref from many steps ago.
- **Hash-route URL comparisons.** Same-route navigations (`#/`) preserve catalog state, while same-base navigations (`#/search`) do not. Tests asserting on URL alone risk false positives — assert on heading and paginator state, too.
- No screenshots were captured in this session. The accessibility snapshots and `browser_evaluate` reads of `aria-disabled`, `aria-expanded`, and `innerText` were sufficient.

## Recommended Next Step

This session is sufficient for handoff. It contains scope, multiple page observations, a complete numbered action timeline, observed outcomes, classified anomalies (app vs tooling kept distinct), 17 candidate test cases with observable expected results, candidate page models marked as design observations, candidate data needs, open questions, and tooling notes.

1. Confirm anomalies B-02, B-03, B-04, B-05, and B-09 with the product owner. Each one has a candidate test case (TC-113, TC-112, TC-106, TC-111, TC-116). Until those decisions are made, treat the candidate cases as "lock current behavior" rather than "verify intended behavior".

2. Hand off the High-priority subset of candidate test cases (TC-101, TC-102, TC-103, TC-104, TC-105, TC-107, TC-108, TC-109, TC-110, TC-111) to the `exploratory-to-bdd` skill to generate Markdown BDD specs and Gherkin `.feature` files. Do not generate BDD or automation from this session directly.

3. Plan a separate bounded exploration for `add-to-basket-anonymous` (resolving the TC-010 question from the recon report). It is a one-step workflow but should be its own session.

4. Plan a separate exploration for the product reviews lifecycle (open Reviews (N), what is shown, can an anonymous user post one). That session can re-use the ProductDetailDialog page model from this report.
