# Automation Candidate Review: Anonymous Product Browsing

| Scenario ID | Scenario | Priority | Recommended Automation Type | Rationale | Risks | Notes |
|---|---|---|---|---|---|---|
| APB-101 | Anonymous catalog initial state | High | Playwright UI | Smoke test of the catalog entry point. Cheap, stable, runs on every PR. | None. | Assert `aria-disabled` on nav controls, not the DOM `disabled` property. |
| APB-102 | Next page advances paginator and content | High | Playwright UI | Foundational pagination contract. | None. | Assert on `status` string and card count, not specific product names. |
| APB-103 | Last page disables Next and shows the remainder | High | Playwright UI | Edge case at the end of the catalog. Detects off-by-one math regressions. | Total count `46` is seed-coupled. | Page-advance loop should bail at a safe upper bound (e.g. 10) in case seed grows. |
| APB-104 | Previous page reverses the paginator | High | Playwright UI | Foundational pagination contract paired with APB-102. | None. | Setup: advance to page N first, then assert Previous. |
| APB-105 | Items-per-page options are 15, 30, 45, 60 | High | Playwright UI | Configuration contract. Detects accidental removal or reordering of a page-size option. | Mat-paginator touch-target intercepts pointer events on the combobox — must use the JavaScript-click workaround documented as anomaly B-01 in the predecessor session. | Once opened, target `mat-option` by `id` (`mat-option-XX`) or by visible text. |
| APB-106 | Items-per-page change preserves leading visible item index | Medium | Playwright UI | Lock-current-behavior regression target for anomaly B-04. Fires the day the paginator anchor strategy changes. | Status is Needs Clarification — Q3 may flip the desired state. | Run in `@needs-clarification` lane so it can be selectively skipped while Q3 is pending. |
| APB-107 | Product card click opens a modal, not a route | High | Playwright UI | Locks the modal-vs-route contract. Tests that rely on URL to detect "navigated to product detail" would fail silently otherwise. | None. | The card click target is `<section role="button">`. Locate by role + accessible name, not by tag. |
| APB-108 | Product detail dialog content for a known product | High | Playwright UI | Specific high-value contract for the detail modal. | Product name, price, and description are seed-coupled. | Scope all assertions to `mat-dialog-container` to avoid catalog-card name collisions. |
| APB-109 | Closing the product detail dialog | High | Playwright UI | Closes the modal lifecycle. Subsequent scenarios that assume the catalog is interactable rely on this. | None. | Assert `mat-dialog-container` is absent after the click, not just that the catalog is visible. |
| APB-110 | Header search routes and renders results | High | Playwright UI | Locks the search-route contract (URL, heading text, result count). | None. | Use `page.url()` ends-with assertion to avoid coupling to base URL. |
| APB-111 | Search applies substring matching | High | Playwright UI | Lock-current-behavior regression target for anomaly B-05. | Status is Needs Clarification — Q4 may resolve to "prefix-only" which would invalidate the Pineapple match. | Run in `@needs-clarification` lane. |
| APB-112 | "Close search" preserves the active query | Medium | Playwright UI | Locks the observed `Close search` behavior (anomaly B-03). | Status is Needs Clarification — Q2 may resolve to "should clear" which inverts the assertion. | Run in `@needs-clarification` lane. |
| APB-113 | Brand "Back to homepage" lands on /search and resets page size | Medium | Playwright UI | Locks the observed brand-button behavior (anomaly B-02). | Status is Needs Clarification — Q1 may resolve to "should land on `#/`". | Run in `@needs-clarification` lane. |
| APB-114 | Catalog has no client-side sort or filter UI | Medium | Playwright UI | Locks the current "discovery only via search and pagination" UX. | Absence-of-feature assertions become liabilities the day the feature is added. | If sort/filter is added intentionally, retire or invert this scenario. |
| APB-115 | Inventory badges render correctly for known seed anchors | Medium | Playwright UI | Anchors badge rendering against specific seed products. | Heavily seed-coupled. | Re-baseline after any seed regeneration. Consider extracting expected (product, badge) pairs into a JSON fixture so the assertion table is data-driven. |
| APB-116 | Triple fetch on opening a product detail dialog | Do Not Automate | Manual | Defect investigation pending Q5. Automating the current count would lock the wrong contract if Q5 resolves to "one fetch is intended". | None until Q5 lands. | When Q5 lands: if "one is intended", flip to "exactly 1 GET" and promote to High. If "three is acceptable", retire. |
| APB-117 | Catalog state is preserved across same-route navigation | Low | Playwright UI | Locks an observed-but-quirky behavior pending Q6. | Status is Needs Clarification. Low-priority because the user-visible consequence is mild. | Defer to nightly regression lane if automated at all. |

## Priority Definitions

- **High** — Core smoke paths, business-critical transactions, stable workflows, high regression risk, security or money-related flows, scenarios that should run in CI.
- **Medium** — Useful regression coverage, moderate business value, flows that are mostly stable, scheduled or nightly test candidates.
- **Low** — Informational checks, exploratory observations, low-risk areas, UI areas likely to change, cases better suited for occasional review.
- **Do Not Automate** — Subjective visual inspection, unstable behavior, one-time exploratory observations, behavior without a clear expected result, unclear or disputed requirements.

## Recommended Automation Types

- Playwright UI
- API
- Unit
- Integration
- Manual
- Do Not Automate
- Needs Clarification

## Suite Assembly

If all scenarios pass Q1–Q6 review and ship, the recommended grouping is:

- **Smoke (CI on every PR):** APB-101, APB-102, APB-103, APB-104, APB-105, APB-107, APB-108, APB-109, APB-110. Nine fast, stable, anonymous-only scenarios; no real auth needed.
- **Regression (nightly):** APB-114, APB-115, APB-117. Less time-sensitive but worth running before each deploy.
- **Needs-clarification lane (manual selection):** APB-106, APB-111, APB-112, APB-113. Tag `@needs-clarification`; surface results in a separate report so a Q-flip doesn't break the main suite.
- **Manual / Investigation:** APB-116 — keep in the spec but excluded from automated runs until Q5 lands.

The needs-clarification lane should run on the same schedule as the smoke lane initially. When Qs land, scenarios graduate to smoke or are retired.
