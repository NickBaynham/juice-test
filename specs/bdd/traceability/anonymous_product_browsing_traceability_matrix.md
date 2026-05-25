# Traceability Matrix: Anonymous Product Browsing

Each row links a scenario in `specs/bdd/markdown/anonymous_product_browsing.md` and `specs/bdd/features/anonymous_product_browsing.feature` back to the source exploration session, the original TC ID in that session, and forward to its automation priority and status.

| Case ID | Feature | Scenario | Source Type | Source Reference | Observed Evidence | Expected Outcome | Automation Priority | Status | Notes |
|---|---|---|---|---|---|---|---|---|---|
| APB-101 | Anonymous Product Browsing | Anonymous catalog initial state | MCP Session | sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md#action-timeline Steps 1–2 (source TC-101) | 15 cards, status `1 – 15 of 46`, Previous `aria-disabled="true"`, Next not disabled. | Default catalog renders with the expected counts and disabled-state | High | Ready | Smoke target |
| APB-102 | Anonymous Product Browsing | Next page advances paginator and content | MCP Session | …Step 3 (source TC-102) | Status changed to `16 – 30 of 46`; 15 cards. | Pagination forward updates status and content | High | Ready | — |
| APB-103 | Anonymous Product Browsing | Last page disables Next and shows the remainder | MCP Session | …Step 5 (source TC-103) | Status `46 – 46 of 46`, 1 card ("Woodruff Syrup 'Forest Master X-Treme'"), Next `aria-disabled="true"`. | Edge case at end of catalog | High | Ready | — |
| APB-104 | Anonymous Product Browsing | Previous page reverses the paginator | MCP Session | …Step 6 (source TC-104) | From `46 – 46 of 46`, Previous reverted to `31 – 45 of 46`. | Pagination backward | High | Ready | — |
| APB-105 | Anonymous Product Browsing | Items-per-page options are 15, 30, 45, 60 | MCP Session | …Steps 9–11 (source TC-105) | mat-option enumeration returned `["15","30","45","60"]`. | Page-size combobox exposes exactly these four options | High | Ready | Mat-paginator touch-target requires JS-click workaround (tooling note B-01) |
| APB-106 | Anonymous Product Browsing | Items-per-page change preserves leading visible item index | MCP Session | …Step 12 (source TC-106) | From page 3 of size 15 (`31 – 45 of 46`), changing to size 30 produced `31 – 46 of 46` (size-30 page 2), not `1 – 30 of 46`. | Paginator anchors to leading visible item index, not page index | Medium | Needs Clarification | Pins anomaly B-04 / PD-1; blocked on Q3 |
| APB-107 | Anonymous Product Browsing | Product card click opens a modal, not a route | MCP Session | …Steps 14–15 (source TC-107) | `mat-dialog-container` present after click; URL stayed at `#/`. | Detail view is a Material modal, not a route | High | Ready | Detail-open target is `<section role="button">`, not `<button>` |
| APB-108 | Anonymous Product Browsing | Product detail dialog content for a known product | MCP Session | …Step 15 (source TC-108) | Dialog text contained name, description "The all-time classic.", price `1.99¤`, "Reviews (2)" expander, "Close Dialog". | Dialog content matches the seed product for Apple Juice (1000ml) | High | Ready | Anchored to seed |
| APB-109 | Anonymous Product Browsing | Closing the product detail dialog | MCP Session | …Step 16 (source TC-109) | After clicking "Close Dialog", dialog dismissed; catalog visible again. | Dialog closes via the explicit Close button | High | Ready | Escape-key dismissal is Open Question Q7 |
| APB-110 | Anonymous Product Browsing | Header search routes and renders results | MCP Session | …Steps 17–18 (source TC-110) | URL `#/search?q=apple`; status `1 – 3 of 3`; result cards as listed. | Search routes to `#/search?q=<query>` and lists matching products | High | Ready | — |
| APB-111 | Anonymous Product Browsing | Search applies substring matching | MCP Session | …Step 18 (source TC-111) | Query `apple` returned Apple Juice (1000ml), Apple Pomace, Pineapple Juice (1000ml). | Substring match including "Pineapple" | High | Needs Clarification | Pins anomaly B-05 / PD-4; blocked on Q4 |
| APB-112 | Anonymous Product Browsing | "Close search" preserves the active query | MCP Session | …Step 19 (source TC-112) | After clicking Close search, URL and results unchanged. | UI collapses but query persists | Medium | Needs Clarification | Pins anomaly B-03 / PD-2; blocked on Q2 |
| APB-113 | Anonymous Product Browsing | Brand "Back to homepage" lands on /search and resets page size | MCP Session | …Step 20 (source TC-113) | URL `#/search?q=apple` → `#/search`; status `1 – 15 of 46`; heading "All Products". | Brand click resets the catalog and lands on `#/search` (no query) | Medium | Needs Clarification | Pins anomaly B-02 / PD-3; blocked on Q1 |
| APB-114 | Anonymous Product Browsing | Catalog has no client-side sort or filter UI | MCP Session | …Step 21 (source TC-114) | Only mat-select in main is the paginator's items-per-page; no sort/filter labelled controls. | Absence-of-sort-or-filter contract | Medium | Ready | Retire or invert if sort/filter is intentionally added later |
| APB-115 | Anonymous Product Browsing | Inventory badges render correctly for known seed anchors | MCP Session | …Steps 8 and 14 (source TC-115) | "Best Juice Shop Salesman Artwork" → "Only 1 left"; "Melon Bike (...)" → "Only 3 left"; "OWASP Juice Shop 'King of the Hill' Facemask" → "Sold Out". | Specific products in the seed expose specific inventory badges | Medium | Ready | Re-baseline if seed changes |
| APB-116 | Anonymous Product Browsing | Triple fetch on opening a product detail dialog | MCP Session | …Network capture after Step 14 (source TC-116) | Three `GET /rest/products/1/reviews → 200 OK` requests. | Currently three; intended count pending Q5 | Do Not Automate | Potential Defect | PD-5; defect investigation |
| APB-117 | Anonymous Product Browsing | Catalog state is preserved across same-route navigation | MCP Session | …Step 7 (source TC-117) | After `browser_navigate("http://127.0.0.1:3000/#/")` from page 3, paginator stayed at `31 – 45 of 46`. | Same-route navigation preserves catalog state | Low | Needs Clarification | Pending Q6; inverse of APB-113 |

## Status Legend

- **Draft** — Spec is in progress and not ready for review.
- **Ready** — Spec is reviewed and ready for execution or automation work.
- **Needs Review** — Spec needs another reviewer pass.
- **Needs Clarification** — Open questions block readiness.
- **Potential Defect** — Observed behavior may not match intended behavior.
- **Automated** — Scenario is covered by an automated test.
- **Do Not Automate** — Scenario should remain manual or exploratory.

## Cross-References

- Session report: [anonymous-product-browsing_session.md](../../../sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md)
- Predecessor: [app_reconnaissance_session.md](../../../sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md)
- Markdown spec: [anonymous_product_browsing.md](../markdown/anonymous_product_browsing.md)
- Gherkin feature: [anonymous_product_browsing.feature](../features/anonymous_product_browsing.feature)
- Automation candidate review: [anonymous_product_browsing_automation_candidates.md](../automation/anonymous_product_browsing_automation_candidates.md)
- BDD quality review: [anonymous_product_browsing_bdd_quality_review.md](../reviews/anonymous_product_browsing_bdd_quality_review.md)
