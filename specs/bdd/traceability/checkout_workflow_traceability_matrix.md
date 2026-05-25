# Traceability Matrix: Checkout Workflow

Each row links a scenario in `specs/bdd/markdown/checkout_workflow.md` and `specs/bdd/features/checkout_workflow.feature` back to a specific step of the source exploration session, the original TC ID in that session, and forward to its automation priority and status.

| Case ID | Feature | Scenario | Source Type | Source Reference | Observed Evidence | Expected Outcome | Automation Priority | Status | Notes |
|---|---|---|---|---|---|---|---|---|---|
| CW-301 | Checkout Workflow | Successful login redirects to /search and surfaces basket badge | MCP Session | sessions/mcp-exploration/juice-shop/checkout-workflow_session.md#action-timeline Steps 2–3 (source TC-301) | `POST /rest/user/login → 200`; URL `#/search`; `localStorage.token` populated; basket badge `4`. | 200 + JWT + redirect + badge | High | Ready | Login-Bender CTF banner is acknowledged but not asserted |
| CW-302 | Checkout Workflow | Basket page route, owner heading, and contents table | MCP Session | …Step 4 (source TC-302) | Cart click → `#/basket`; heading "Your Basket (bender@juice-sh.op)"; 4 rows. | Basket route + heading + contents table | High | Ready | Basket is a route, not a modal |
| CW-303 | Checkout Workflow | Basket total renders an unrounded floating-point sum | MCP Session | …Step 4 (source TC-303) | `Total Price: 5058.469999999999¤`. | Total contains `5058.46` substring | High | Needs Clarification | Pins PD-1; blocked on Q1 |
| CW-304 | Checkout Workflow | Address selection enables Continue | MCP Session | …Step 6 (source TC-304) | Address radio checked → Continue `disabled === false`. | Continue enables on selection | High | Ready | Foundational selection contract |
| CW-305 | Checkout Workflow | Address Continue aria-label is wrong but navigates to delivery-method | MCP Session | …Steps 5–7 (source TC-305) | Continue aria-label `"Proceed to payment selection"`; click → `#/delivery-method`. | Wrong label, correct destination | Medium | Potential Defect | Pins PD-2 first instance; blocked on Q2 |
| CW-306 | Checkout Workflow | Delivery options expose three speeds with prices and durations | MCP Session | …Step 8 (source TC-306) | One Day 0.99¤/1d, Fast 0.50¤/3d, Standard 0.00¤/5d. | Three rows with the prices and durations | High | Ready | Pricing contract |
| CW-307 | Checkout Workflow | Delivery Continue aria-label is wrong but navigates to payment | MCP Session | …Steps 8–10 (source TC-307) | Continue aria-label `"Proceed to delivery method selection"`; click → `#/payment/shop`. | Wrong label, correct destination | Medium | Potential Defect | Pins PD-2 second instance; blocked on Q2 |
| CW-308 | Checkout Workflow | Payment screen exposes saved card, wallet section, and three expanders | MCP Session | …Step 11 (source TC-308) | Saved card `************6208`/Bender/2/2081; Wallet 0.00; three expanders. | Saved card + wallet + three expanders | High | Ready | Payment-screen surface lock |
| CW-309 | Checkout Workflow | Payment Continue aria-label is correct | MCP Session | …Steps 12–13 (source TC-309) | Continue aria-label `"Proceed to review"`; click → `#/order-summary`. | Correct label | Medium | Ready | Contrast with CW-305/CW-307 |
| CW-310 | Checkout Workflow | Order summary review screen contents | MCP Session | …Steps 13–14 (source TC-310) | Address panel, Payment Method panel (with `Card ending in 6208`), four-row Order Summary table. | Review screen contains the four labelled parts | High | Ready | Last-point-of-review contract |
| CW-311 | Checkout Workflow | Order summary payment method shows stray quote | MCP Session | …Step 14 (source TC-311) | Payment Method panel displays `Card Holder" Bender`. | Stray `"` between Holder and Bender | Medium | Potential Defect | Pins PD-3; blocked on Q3 |
| CW-312 | Checkout Workflow | Order placement returns 200 and navigates to completion | MCP Session | …Step 16 (source TC-312) | `POST /rest/basket/3/checkout → 200`; URL `#/order-completion/130f-1a42625a87f16189`. | 200 + completion URL | High | Ready | Revenue moment |
| CW-313 | Checkout Workflow | Post-order basket badge is zero | MCP Session | …Step 16 (source TC-313) | Basket badge `0` after completion. | Badge `0` post-order | High | Ready | Cheap UX assertion |
| CW-314 | Checkout Workflow | Order completion page contains a Track Orders link with matching id | MCP Session | …Step 16 (source TC-314) | Track Orders link `/url: "#/track-result/new?id=130f-1a42625a87f16189"`. | id propagation from URL path to link query param | High | Ready | — |
| CW-315 | Checkout Workflow | Order completion line total has mixed decimal precision | MCP Session | …Step 17 (source TC-315) | "Salesman Artwork 5000¤ 1 5000.00¤". | Unit `5000¤`, line total `5000.00¤` | Medium | Potential Defect | Pins PD-5; blocked on Q5 |
| CW-316 | Checkout Workflow | Tweet share intent embeds the full product list | MCP Session | …Step 17 (source TC-316) | Twitter intent URL contains URL-encoded list of every purchased product. | Per-product list in share text | Do Not Automate | Potential Defect | Pins PD-4; blocked on Q4 (manual review until decided) |
| CW-317 | Checkout Workflow | Whoami endpoint is called multiple times per checkout flow | MCP Session | …Step 17 (source TC-317) | Six `whoami` calls observed across the flow. | ≥5 calls per flow | Do Not Automate | Potential Defect | Pins PD-6; blocked on Q6 |
| CW-318 | Checkout Workflow | Collapsed Add-new-card expander leaks options into the accessibility tree | MCP Session | …Step 11 (source TC-318) | Snapshot exposed 12 month + 20 year options below collapsed expander. | Options exposed when expander collapsed | Medium | Potential Defect | Pins PD-7; blocked on Q7 |
| CW-319 | Checkout Workflow | Post-login redirect target is /search | MCP Session | …Step 3 (source TC-319) | URL after login was `#/search`. | URL becomes `#/search` | Medium | Needs Clarification | Cross-feature with anonymous-product-browsing APB-113 |
| CW-320 | Checkout Workflow | Order ID is reachable via track-order endpoint | MCP Session | …Step 17 (source TC-320) | `GET /rest/track-order/130f-1a42625a87f16189 → 200`. | Order details reachable by id only | Do Not Automate | Potential Defect | Intentional Juice Shop CTF surface; awareness only — do not export |

## Status Legend

- **Draft** — Spec is in progress and not ready for review.
- **Ready** — Spec is reviewed and ready for execution or automation work.
- **Needs Review** — Spec needs another reviewer pass.
- **Needs Clarification** — Open questions block readiness.
- **Potential Defect** — Observed behavior may not match intended behavior.
- **Automated** — Scenario is covered by an automated test.
- **Do Not Automate** — Scenario should remain manual or exploratory.

## Cross-References

- Session report: [checkout-workflow_session.md](../../../sessions/mcp-exploration/juice-shop/checkout-workflow_session.md)
- Predecessor sessions: [app_reconnaissance](../../../sessions/mcp-exploration/juice-shop/app_reconnaissance_session.md), [anonymous-product-browsing](../../../sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md), [login-validation](../../../sessions/mcp-exploration/juice-shop/login-validation_session.md)
- Markdown spec: [checkout_workflow.md](../markdown/checkout_workflow.md)
- Gherkin feature: [checkout_workflow.feature](../features/checkout_workflow.feature)
- Automation candidate review: [checkout_workflow_automation_candidates.md](../automation/checkout_workflow_automation_candidates.md)
- BDD quality review: [checkout_workflow_bdd_quality_review.md](../reviews/checkout_workflow_bdd_quality_review.md)
- Related sibling spec: [anonymous_product_browsing.md](../markdown/anonymous_product_browsing.md) — APB-113 should be decided jointly with CW-319 (Q8 spans both)
