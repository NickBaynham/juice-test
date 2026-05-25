# Feature: Anonymous Product Browsing

## Business Goal

Let an anonymous Juice Shop user discover the product catalog through pagination, items-per-page selection, product detail dialogs, and header search — and lock the v20.0.0 observed behavior so any future change to navigation, modal contract, search semantics, or paginator state is noticed. The catalog is the entry point for every other shopping flow; if it regresses, every downstream feature loses its foothold.

## Source Material

- Exploration session: `sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md`
- Predecessor session: `sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md`
- Browser/MCP observations: `.playwright-mcp/page-2026-05-25T18-14-18-062Z.yml` (baseline), `.playwright-mcp/page-2026-05-25T18-14-58-605Z.yml`, `.playwright-mcp/page-2026-05-25T18-15-12-946Z.yml`, `.playwright-mcp/page-2026-05-25T18-15-23-249Z.yml` (last page), `.playwright-mcp/page-2026-05-25T18-15-35-593Z.yml`, `.playwright-mcp/page-2026-05-25T18-18-54-338Z.yml` (size 30), `.playwright-mcp/page-2026-05-25T18-20-10-640Z.yml` (product detail dialog), `.playwright-mcp/page-2026-05-25T18-20-34-852Z.yml` (dialog closed), `.playwright-mcp/page-2026-05-25T18-21-02-971Z.yml` (search results), `.playwright-mcp/page-2026-05-25T18-21-16-669Z.yml` (close search), `.playwright-mcp/page-2026-05-25T18-21-28-535Z.yml` (brand button).
- Related notes: This is the second bounded session in the `juice-shop` exploration set. Twelve of the seventeen scenarios are direct ports of TC-101–TC-117 from the session report; the remaining five surface anomalies B-02 through B-05 and B-09 from that report.

## Assumptions

- The seed catalog contains exactly 46 products, default page size 15, items-per-page options `[15, 30, 45, 60]`. If the seed is rebuilt with a different count, every assertion that names `46` or `1 – 15 of 46` will need to be re-parameterized.
- Apple Juice (1000ml), Apple Pomace, and Pineapple Juice (1000ml) are the only products in the seed whose name contains the substring `apple`. If the seed changes, the search scenario APB-111 will need updating.
- Known inventory-badge anchors in the seed: "Best Juice Shop Salesman Artwork" ("Only 1 left"), "Melon Bike (Comeback-Product 2018 Edition)" ("Only 3 left"), "OWASP Juice Shop 'King of the Hill' Facemask" ("Sold Out"). If these change, APB-115 must be updated.
- The first product on page 1 has product id `1` (Apple Juice 1000ml), confirmed by the observed `GET /rest/products/1/reviews` request when the dialog opens. This assumption underpins APB-116.
- The product detail dialog is a Material `mat-dialog-container` modal that does not change the URL. Confirmed in the session; this assumption holds across all detail-related scenarios (APB-107, APB-108, APB-109, APB-116).
- The catalog state being "sticky" across same-route navigation (APB-117) is observed in the session; intent is open (see Open Question Q6).
- The `¤` currency symbol on product cards is carried over as benign training-app behavior (carried forward from the App Reconnaissance session); not asserted here.

## Open Questions

- **Q1** — Is "Back to homepage" supposed to land on `#/` or `#/search`? Today it lands on `#/search` and resets page size from any value back to 15 (B-02). Until confirmed, APB-113 locks the current behavior.
- **Q2** — Should the header "Close search" button clear the active query, or only collapse the input UI? Today it preserves the query (B-03). APB-112 locks the current behavior.
- **Q3** — Is the leading-visible-item-index preservation on items-per-page change intentional? Moving from page 3 of size 15 (`31 – 45 of 46`) to size 30 lands on page 2 of size 30 (`31 – 46 of 46`), not page 1 of size 30 (B-04). APB-106 locks the current behavior.
- **Q4** — Is substring matching the intended search semantics? Today `apple` returns Apple Juice, Apple Pomace, AND Pineapple Juice (B-05). APB-111 locks the current behavior.
- **Q5** — Are the three identical `GET /rest/products/<id>/reviews` calls on dialog open intentional, or Angular subscription churn? APB-116 captures the observation under Defect Investigation.
- **Q6** — Is page-state stickiness across `browser_navigate("#/")` intentional? Today a navigate back to `#/` from page 3 leaves the paginator on page 3. APB-117 captures the observation as Exploratory Follow-Up.
- **Q7** — Does pressing Escape close the product detail dialog? Not exercised in the session. Not a scenario here; recorded as an open question for the next bounded session.

## Potential Defects or Ambiguities

- **PD-1 (UX)** — Items-per-page change preserves the leading visible item index rather than the page index (B-04). Tied to APB-106. Severity: Low / Needs Clarification.
- **PD-2 (UX)** — Header "Close search" button collapses the input UI but does not clear the active query or change the URL or results (B-03). Tied to APB-112. Severity: Low / Needs Clarification.
- **PD-3 (Navigation)** — Brand button "Back to homepage" navigates to `#/search` rather than `#/`, also implicitly resets page size (B-02). Tied to APB-113. Severity: Low / Needs Clarification.
- **PD-4 (Search semantics)** — Header search applies substring matching to product names; `apple` returns "Pineapple Juice (1000ml)" (B-05). Tied to APB-111. Severity: Low / Needs Clarification.
- **PD-5 (Performance / Networking)** — Opening a product detail dialog triggers three identical `GET /rest/products/<id>/reviews` requests (B-09). Tied to APB-116. Severity: Low / Needs Clarification.

## Scenarios

### Scenario: Anonymous catalog initial state

**Scenario ID:** APB-101
**Tags:** `@ui` `@smoke` `@catalog` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Smoke test of the catalog entry point. Cheap, stable, runs on every PR.

#### Given

- An anonymous user opens the Juice Shop landing page.

#### When

- No interaction has occurred yet.

#### Then

- The heading reads "All Products".
- 15 product cards are rendered.
- The paginator status reads `1 – 15 of 46`.
- The Previous-page navigation control is disabled.
- The Next-page navigation control is enabled.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Expected total count | 46 | App seed | Hardcoded to seed |
| Expected default page size | 15 | App seed | Hardcoded to seed |

#### Observed Evidence

- Step 1 of the Action Timeline (`page-2026-05-25T18-14-18-062Z.yml`): catalog rendered, "All Products", 15 cards, status `1 – 15 of 46`. Step 2 evaluate read confirmed `prev_aria_disabled === "true"` and `next_aria_disabled === null`.

#### Notes

- Disabled state on paginator nav controls is reflected via `aria-disabled`, not the DOM `disabled` property (anomaly B-08).

---

### Scenario: Next page advances paginator and content

**Scenario ID:** APB-102
**Tags:** `@ui` `@catalog` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Foundational pagination contract.

#### Given

- An anonymous user is on page 1 of the catalog.

#### When

- The user clicks the Next-page control.

#### Then

- The paginator status reads `16 – 30 of 46`.
- 15 different product cards are rendered.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Pure navigation |

#### Observed Evidence

- Step 3 (`page-2026-05-25T18-14-58-605Z.yml`): status changed to `16 – 30 of 46`; first three cards Lemon Juice (500ml), Melon Bike (Only 3 left), Melon Juice (1000ml).

#### Notes

- The specific product names on page 2 depend on the seed; the scenario asserts the *count* and *status string*, not specific names.

---

### Scenario: Last page disables Next and shows the remainder

**Scenario ID:** APB-103
**Tags:** `@ui` `@catalog` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Edge case at the end of the catalog. Detects off-by-one regressions in pagination math.

#### Given

- An anonymous user is on the catalog.

#### When

- The user advances pages until the final page.

#### Then

- The paginator status reads `46 – 46 of 46`.
- Exactly 1 product card is rendered.
- The Next-page navigation control is disabled.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Expected last product name | Woodruff Syrup "Forest Master X-Treme" | App seed | Optional anchor; counts and status are the primary assertions |

#### Observed Evidence

- Step 5 (`page-2026-05-25T18-15-23-249Z.yml`): status `46 – 46 of 46`, article_count 1, `next_aria_disabled === "true"`.

---

### Scenario: Previous page reverses the paginator

**Scenario ID:** APB-104
**Tags:** `@ui` `@catalog` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Foundational pagination contract paired with APB-102.

#### Given

- An anonymous user is on page N of the catalog (where N > 1).

#### When

- The user clicks the Previous-page control.

#### Then

- The paginator status reflects page N-1.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Pure navigation |

#### Observed Evidence

- Step 6 (`page-2026-05-25T18-15-35-593Z.yml`): from last page (`46 – 46 of 46`), Previous reverted to `31 – 45 of 46`.

---

### Scenario: Items-per-page options are 15, 30, 45, 60

**Scenario ID:** APB-105
**Tags:** `@ui` `@catalog` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Configuration contract. Detects accidental removal or reordering of a page-size option.

#### Given

- An anonymous user is on the catalog.

#### When

- The user opens the items-per-page combobox.

#### Then

- The combobox lists exactly four options, in this order: 15, 30, 45, 60.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Configuration assertion |

#### Observed Evidence

- Step 11 of the Action Timeline: `mat-option` enumeration returned `["15", "30", "45", "60"]`.

#### Notes

- The combobox is overlaid by a Material touch-target div that intercepts pointer events; automation must click the touch-target div via JavaScript fallback (Tool Workaround documented in the predecessor session report).

---

### Scenario: Items-per-page change preserves leading visible item index

**Scenario ID:** APB-106
**Tags:** `@ui` `@catalog` `@needs-clarification` `@potential-defect`
**Automation Priority:** Medium
**Priority Rationale:** Pins anomaly B-04 / PD-1 as "lock current behavior" until Q3 is decided. Failure means the paginator anchor strategy changed.

#### Given

- An anonymous user is viewing a paginator window `S – E of N`.

#### When

- The user changes the items-per-page from `s1` to a larger `s2`.

#### Then

- The new paginator window's leading item index equals `S` (clamped to the nearest page boundary of size `s2`).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Starting page | 3 of size 15 → `31 – 45 of 46` | Test runner | Reproducible example |
| New size | 30 | Test runner | Expected result `31 – 46 of 46` |

#### Observed Evidence

- Step 12 of the Action Timeline: changing from size 15 on page 3 to size 30 produced status `31 – 46 of 46` with 16 cards rendered and Next disabled.

#### Notes

- The intuitive alternative (always reset to page 1) is *not* what this app does. This scenario locks the observed behavior; Q3 will decide whether to flip the assertion.

---

### Scenario: Product card click opens a modal, not a route

**Scenario ID:** APB-107
**Tags:** `@ui` `@catalog` `@product-detail` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Locks the modal-vs-route contract. Tests that rely on URL changes to detect "navigated to product detail" will fail silently otherwise.

#### Given

- An anonymous user is on the catalog.

#### When

- The user clicks a product card's "Click for more information" affordance.

#### Then

- A Material dialog overlay is present in the DOM.
- The URL is unchanged from the catalog URL.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Product opened | Apple Juice (1000ml) | App seed | First product on page 1 |

#### Observed Evidence

- Step 14 (`page-2026-05-25T18-20-10-640Z.yml`): `mat-dialog-container` present; URL stayed at `#/`.

#### Notes

- The card's detail-open affordance is a `<section role="button">`, not a `<button>`. Locator should target by role or `aria-label="Click for more information about the product"`, not by tag.

---

### Scenario: Product detail dialog content for a known product

**Scenario ID:** APB-108
**Tags:** `@ui` `@product-detail` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Specific high-value contract for the detail modal. Detects regressions in product name, price, or review-count display.

#### Given

- An anonymous user has opened the Apple Juice (1000ml) product detail dialog.

#### When

- The user inspects the dialog content.

#### Then

- The dialog contains a top-level heading with the text "Apple Juice (1000ml)".
- The dialog contains the price string "1.99¤".
- The dialog contains an expandable "Reviews (2)" button.
- The dialog contains a "Close Dialog" button.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Product name | Apple Juice (1000ml) | App seed | — |
| Product price | 1.99¤ | App seed | — |
| Reviews count | 2 | App seed | Underpins the expander's label |

#### Observed Evidence

- Step 15: dialog text contained "Apple Juice (1000ml) / The all-time classic. / 1.99¤ / Reviews (2) / close / Close".

#### Notes

- The currency symbol `¤` is intentional Juice Shop branding; carried forward from the App Reconnaissance session.

---

### Scenario: Closing the product detail dialog

**Scenario ID:** APB-109
**Tags:** `@ui` `@product-detail` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Closes the modal lifecycle. Tests that open a dialog and assume the next action runs against the catalog need this to be reliable.

#### Given

- An anonymous user has a product detail dialog open.

#### When

- The user clicks the "Close Dialog" button.

#### Then

- No Material dialog overlay is present in the DOM.
- The catalog product grid is visible again.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Pure UI dismissal |

#### Observed Evidence

- Step 16 (`page-2026-05-25T18-20-34-852Z.yml`): dialog dismissed; catalog visible again.

#### Notes

- Does pressing Escape also close the dialog? Not exercised; recorded as Open Question Q7.

---

### Scenario: Header search routes and renders results

**Scenario ID:** APB-110
**Tags:** `@ui` `@search` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Locks the search-route contract: URL pattern, heading text, and result count format.

#### Given

- An anonymous user is on the catalog.

#### When

- The user opens header search, types `apple`, and presses Enter.

#### Then

- The URL is `#/search?q=apple`.
- The heading reads "Search Results - apple".
- The paginator status reads `1 – 3 of 3`.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Search query | apple | Test runner | Matches three known products in the seed |
| Expected result count | 3 | App seed | — |

#### Observed Evidence

- Steps 17–18 (`page-2026-05-25T18-21-02-971Z.yml`): URL = `#/search?q=apple`; status `1 – 3 of 3`; result cards Apple Juice (1000ml), Apple Pomace, Pineapple Juice (1000ml).

---

### Scenario: Search applies substring matching

**Scenario ID:** APB-111
**Tags:** `@ui` `@search` `@needs-clarification` `@potential-defect` `@automatable`
**Automation Priority:** High
**Priority Rationale:** Pins anomaly B-05 / PD-4 as "lock current behavior" until Q4 is decided. Failure means the matching strategy changed (e.g., to prefix-only or whole-word).

#### Given

- An anonymous user is on the catalog with the seed dataset.

#### When

- The user searches for `apple`.

#### Then

- The result set contains "Apple Juice (1000ml)".
- The result set contains "Apple Pomace".
- The result set contains "Pineapple Juice (1000ml)".

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Search query | apple | Test runner | Substring shared by three product names |

#### Observed Evidence

- Step 18: the three named products were the entire result set (`1 – 3 of 3`).

#### Notes

- "Pineapple" matching "apple" is the indicator of substring vs prefix/whole-word semantics.

---

### Scenario: "Close search" preserves the active query

**Scenario ID:** APB-112
**Tags:** `@ui` `@search` `@needs-clarification` `@potential-defect` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Pins anomaly B-03 / PD-2 as "lock current behavior" until Q2 is decided.

#### Given

- An anonymous user has performed a search and is on `#/search?q=apple` with 3 visible results.

#### When

- The user clicks the header "Close search" button.

#### Then

- The URL is unchanged.
- The result set is unchanged.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Search query | apple | Test runner | Reuse the APB-110 setup |

#### Observed Evidence

- Step 19 (`page-2026-05-25T18-21-16-669Z.yml`): URL stayed at `#/search?q=apple`; result count and content unchanged.

#### Notes

- The button collapses the input UI but does not clear the query. A user clicking the close icon may reasonably expect search to be cleared — recorded as PD-2.

---

### Scenario: Brand "Back to homepage" lands on `#/search` and resets page size

**Scenario ID:** APB-113
**Tags:** `@ui` `@navigation` `@needs-clarification` `@potential-defect` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Pins anomaly B-02 / PD-3 as "lock current behavior" until Q1 is decided.

#### Given

- An anonymous user is on any `#/search?q=...` route.

#### When

- The user clicks the header brand "Back to homepage" button.

#### Then

- The URL becomes `#/search` (no query parameter).
- The heading reads "All Products".
- The paginator status reads `1 – 15 of 46` (page size reset to 15 regardless of previous selection).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Starting URL | `#/search?q=apple` | Test runner | Reuse the APB-110 setup |
| Prior page size | 30 (any non-default) | Test runner | Documents the reset |

#### Observed Evidence

- Step 20 (`page-2026-05-25T18-21-28-535Z.yml`): URL changed from `#/search?q=apple` to `#/search`; status `1 – 15 of 46`; article count 15; heading "All Products".

#### Notes

- Two distinct "reset" semantics exist in this app: hard `browser_navigate("#/")` preserves catalog state (APB-117), but a brand click resets it. Tests asserting on URL alone will miss this difference.

---

### Scenario: Catalog has no client-side sort or filter UI

**Scenario ID:** APB-114
**Tags:** `@ui` `@catalog` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Locks the current "discovery only via search and pagination" UX. Detects accidental introduction of a half-built sort or filter control.

#### Given

- An anonymous user is on the catalog.

#### When

- The user inspects the main content region.

#### Then

- The only combobox inside the main content region is the paginator's items-per-page selector.
- No control labelled or aria-labelled with "sort" or "filter" is present.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Not applicable | — | — | Absence-of-feature assertion |

#### Observed Evidence

- Step 21: query for `main mat-select, main [role="combobox"], main [class*="sort"], main [class*="filter"]` returned only the paginator combobox.

#### Notes

- This scenario is an absence-of-feature lock. If sort/filter is intentionally added later, the scenario should be retired or inverted.

---

### Scenario: Inventory badges render correctly for known seed anchors

**Scenario ID:** APB-115
**Tags:** `@ui` `@catalog` `@automatable`
**Automation Priority:** Medium
**Priority Rationale:** Anchors badge rendering against specific seed products. Detects badge-string changes and seed drift.

#### Given

- An anonymous user is on the catalog.

#### When

- The user inspects three specific product cards in the seed.

#### Then

- "Best Juice Shop Salesman Artwork" exposes a complementary badge "Only 1 left".
- "Melon Bike (Comeback-Product 2018 Edition)" exposes "Only 3 left".
- "OWASP Juice Shop 'King of the Hill' Facemask" exposes "Sold Out".

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Anchor product 1 | Best Juice Shop Salesman Artwork → "Only 1 left" | App seed | — |
| Anchor product 2 | Melon Bike (Comeback-Product 2018 Edition) → "Only 3 left" | App seed | — |
| Anchor product 3 | OWASP Juice Shop "King of the Hill" Facemask → "Sold Out" | App seed | — |

#### Observed Evidence

- Steps 8 (page-size-30 expansion) and 14 (full snapshot): badges enumerated as listed.

#### Notes

- Inventory state is mutable in principle; if Juice Shop ever lets anonymous users purchase, this scenario must be re-baselined after the suite runs against a freshly-seeded environment.

---

### Scenario: Triple fetch on opening a product detail dialog

**Scenario ID:** APB-116
**Tags:** `@ui` `@product-detail` `@potential-defect` `@needs-clarification` `@manual-review`
**Automation Priority:** Do Not Automate
**Priority Rationale:** Pins anomaly B-09 / PD-5 for defect investigation. Pending Q5; automating an unintended count would lock the wrong contract.

#### Given

- An anonymous user is on the catalog.

#### When

- The user opens the Apple Juice (1000ml) product detail dialog.

#### Then

- (Currently observed) three identical `GET` requests are sent to `/rest/products/1/reviews`.

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Product opened | Apple Juice (1000ml) | App seed | Product id 1 |
| Currently observed request count | 3 | Network capture | Expected count pending Q5 |

#### Observed Evidence

- Network capture after Step 14: three sequential `GET http://127.0.0.1:3000/rest/products/1/reviews → 200 OK` entries.

#### Notes

- Decision pending Q5. If Q5 resolves to "one fetch is intended", flip the assertion to "exactly 1 GET" and promote to High. If "three is acceptable", retire the scenario and document the observation in the session report only.

---

### Scenario: Catalog state is preserved across same-route navigation

**Scenario ID:** APB-117
**Tags:** `@ui` `@catalog` `@navigation` `@needs-clarification` `@exploratory-follow-up`
**Automation Priority:** Low
**Priority Rationale:** Locks an observed-but-quirky behavior pending Q6. Low priority because the user-visible consequence is mild (a returning user sees the same page they left) and the test would be slow if it serialized properly.

#### Given

- An anonymous user has advanced to page 3 of the catalog.

#### When

- The user navigates to `#/` (the same route).

#### Then

- The paginator remains on page 3 (`31 – 45 of 46` at default page size, or its size-30 equivalent if the size was changed).

#### Test Data

| Field | Value | Source | Notes |
|---|---|---|---|
| Starting page | 3 of size 15 | Test runner | — |

#### Observed Evidence

- Step 7 (`page-2026-05-25T18-15-45-210Z.yml`): after `browser_navigate("http://127.0.0.1:3000/#/")` from last page, the paginator status was still `31 – 45 of 46`.

#### Notes

- This is the inverse of the brand-button behavior in APB-113. A brand click *does* reset the catalog; a same-route navigate does *not*. Pending Q6 resolution.
