# Automation Candidate Review: Checkout Workflow

| Scenario ID | Scenario | Priority | Recommended Automation Type | Rationale | Risks | Notes |
|---|---|---|---|---|---|---|
| CW-301 | Successful login redirects to /search and surfaces basket badge | High | Playwright UI + API listener | Smoke entry into authenticated flows. Cheap and stable. | Seed credential is publicly documented but could be rotated on a future Juice Shop release. | Listen for `POST /rest/user/login` and assert 200 + JWT shape; assert URL + badge after. |
| CW-302 | Basket page route, owner heading, and contents table | High | Playwright UI | Locks basket route + ownership heading. | Seed-coupled row count (4). | Read row count dynamically; assert badge equals row count rather than literal 4. |
| CW-303 | Basket total renders an unrounded floating-point sum | High | Playwright UI | Pins PD-1. Detects the day someone adds a currency formatter. | Q1 may invalidate; tag `@needs-clarification`. | Substring assertion on `5058.46`, not exact equality. |
| CW-304 | Address selection enables Continue | High | Playwright UI | Foundational selection contract. | None. | One radio + one button assertion. |
| CW-305 | Address Continue aria-label is wrong but navigates to delivery-method | Medium | Playwright UI (a11y) | Pins PD-2. Pairs with CW-307. | Q2 may flip both labels. | Assert accessible name AND navigation; either change is meaningful. |
| CW-306 | Delivery options expose three speeds with prices and durations | High | Playwright UI | Pricing contract. | Pricing values are seed/config-coupled. | Extract expected table into `expected_seed.json`. |
| CW-307 | Delivery Continue aria-label is wrong but navigates to payment | Medium | Playwright UI (a11y) | Pins PD-2 second instance. | Q2 may flip both labels. | Pair with CW-305 in the same a11y suite. |
| CW-308 | Payment screen exposes saved card, wallet section, and three expanders | High | Playwright UI | Payment-surface lock. | Seed-coupled card (`************6208`); expiry `2/2081` is hardcoded. | If card is rotated, fail loudly with a clear seed-mismatch message. |
| CW-309 | Payment Continue aria-label is correct | Medium | Playwright UI (a11y) | Locks the correctly-labelled button so a regression toward C-02-style mistakes is caught. | None. | One-line accessible-name assertion. |
| CW-310 | Order summary review screen contents | High | Playwright UI | Last-point-of-review contract. | Seed-coupled totals. | Use `expected_seed.json` totals. |
| CW-311 | Order summary payment method shows stray quote | Medium | Playwright UI | Pins PD-3. | Q3 may invalidate; tag `@needs-clarification`. | Literal substring assertion on `Card Holder" Bender`. Escape the quote in the test code. |
| CW-312 | Order placement returns 200 and navigates to completion | High | Playwright UI + API listener | Revenue moment. Asserts both UI navigation and the API contract that fires the order. | Order placement mutates DB state; nightly runs need a re-seed or rolling test account. | Regex-match the order-id pattern, never assert a literal id. |
| CW-313 | Post-order basket badge is zero | High | Playwright UI | Cheap follow-on assertion after CW-312. | None. | Pair with CW-312 in the same scenario file. |
| CW-314 | Order completion page contains a Track Orders link with matching id | High | Playwright UI | Locks order-id propagation. | None. | Read id from URL path, assert link href ends with `?id=<id>`. |
| CW-315 | Order completion line total has mixed decimal precision | Medium | Playwright UI | Pins PD-5. | Q5 may invalidate; tag `@needs-clarification`. | Exact text assertion on both cells. |
| CW-316 | Tweet share intent embeds the full product list | Do Not Automate | Manual | Defect investigation pending Q4. Automating the current behavior locks privacy posture before decision. | None until Q4 lands. | When Q4 lands: if "strip products", flip to negative assertion and promote. |
| CW-317 | Whoami endpoint is called multiple times per checkout flow | Do Not Automate | Manual / Performance Review | Defect investigation pending Q6 (call budget). | None until Q6 lands. | When Q6 lands: assert exact budget. |
| CW-318 | Collapsed Add-new-card expander leaks options into the accessibility tree | Medium | Playwright UI (a11y) | Pins PD-7. | Q7 may invalidate (desired state may be "hidden"); tag `@needs-clarification`. | Run in a dedicated `@a11y @needs-clarification` lane. |
| CW-319 | Post-login redirect target is /search | Medium | Playwright UI | Pins the current post-login redirect. Should be decided jointly with the anonymous-product-browsing APB-113 brand-button scenario. | Q8 may invalidate; tag `@needs-clarification`. | If Q8 lands, both this and APB-113 flip together. |
| CW-320 | Order ID is reachable via track-order endpoint | Do Not Automate | Manual / Security Review | Intentional Juice Shop CTF surface. Automating exports an IDOR contract that does not generalize. | None. | Awareness scenario; remove from spec on export to any non-CTF product. |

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

If all scenarios pass Q1–Q8 review and ship, the recommended grouping is:

- **Smoke (CI on every PR; requires a re-seeded environment or rolling test account):** CW-301, CW-302, CW-304, CW-306, CW-308, CW-310, CW-312, CW-313, CW-314. Nine scenarios that walk the entire end-to-end happy path.
- **Regression (nightly):** CW-309. Could include CW-302 totals again with different seed accounts when available.
- **Needs-clarification lane (manual selection):** CW-303, CW-305, CW-307, CW-311, CW-315, CW-318, CW-319. Tag `@needs-clarification`; surface results in a separate report so a Q-flip doesn't break the main suite.
- **Manual / Investigation:** CW-316, CW-317, CW-320.

### Environment / fixture requirements

- The smoke and regression lanes need a way to repeatedly run the end-to-end checkout without exhausting bender's seed or polluting his order history. Two acceptable options:
  - **Per-run re-seed:** before each test run, drop and re-create the Juice Shop SQLite DB. Fast and deterministic but requires DB access.
  - **Rolling test account:** create a fresh user per run with a known basket, address, and card. Slower but no DB access required.
- The downstream automation skill should pick one and document the choice in the framework README. Either way, `expected_seed.json` should encode the basket contents, address, card, and expected totals so a seed change surfaces as a fixture mismatch rather than a misleading test failure.
