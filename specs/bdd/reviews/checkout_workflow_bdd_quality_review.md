# BDD Quality Review: Checkout Workflow

## Summary

The Checkout Workflow feature spec covers 20 scenarios derived from one focused MCP exploration session against OWASP Juice Shop v20.0.0. The scenarios cleanly walk the end-to-end happy path (login → basket → address → delivery → payment → review → order placement → completion) and separately pin seven observed quirks that need product-owner clarification (basket FP total, two off-by-one aria-labels, stray-quote in payment summary, mixed decimal precision, share-intent privacy, whoami chattiness, collapsed-expander a11y leak), one cross-feature open question (post-login redirect target), and one intentional Juice Shop CTF surface (IDOR via track-order endpoint).

Every scenario has a unique ID, tags, automation priority, justified rationale, test data, and observed evidence tied to a specific step in the session report's Action Timeline.

The spec is **ready for review and partial automation**. Twelve scenarios (CW-301, CW-302, CW-304, CW-306, CW-308, CW-309, CW-310, CW-312, CW-313, CW-314, plus CW-309) are clean contracts that can be automated immediately. Seven scenarios are tagged `@needs-clarification` and should run in a separate lane until the corresponding Open Questions are resolved. Three scenarios are `@manual-review` and Do Not Automate.

## Review Results

| Check | Status | Notes |
|---|---|---|
| Scenarios are focused on one behavior | Pass | The end-to-end pipeline is split into 12 focused scenarios (one per page transition / per assertion). Where multiple facts share a page (e.g., CW-310's address + payment + summary table on `#/order-summary`), they describe one cohesive review-screen state. |
| Given/When/Then steps are logically ordered | Pass | Background establishes the authenticated entry point. Each scenario adds the specific Given it needs (basket present, on address page, etc.). |
| Expected outcomes are clear and testable | Pass | Every Then step is concrete (visible status string, URL pattern, response code, attribute presence, table row count). No "looks correct" or "behaves properly". |
| Assumptions are listed | Pass | Seven assumptions covering seed credential intact, seed basket / address / card, non-destructive order placement, CTF-challenge banner context, review-screen stop-without-commit pattern, and order-ID format. |
| Open questions are listed | Pass | Nine open questions (Q1–Q9), each tied to specific scenarios. Q8 is explicitly cross-feature (with anonymous-product-browsing APB-113). |
| Observed vs intended behavior is separated | Pass | Scenarios that lock current observed behavior carry `@needs-clarification` and explicit "lock current behavior" rationale. Behaviors with clear intent (CW-301, CW-302, CW-304, CW-306, CW-308, CW-309, CW-310, CW-312, CW-313, CW-314) are not so tagged. |
| Potential defects are identified | Pass | Seven potential defects (PD-1 through PD-7) called out with severity and traceability to scenarios. PD-2 is correctly noted as covering two distinct scenarios (address Continue + delivery Continue). |
| Test data is identified | Pass | Every scenario has a Test Data table or an explicit "Not applicable" with reason. Seed-coupled values are flagged as re-baseline candidates. |
| Automation priority is justified | Pass | Each scenario has a one-line Priority Rationale. Automation candidate review elaborates with risks, environment requirements, and suite assembly. |
| Traceability is preserved | Pass | Every scenario appears in the matrix with a specific source-step reference (e.g. "Action Timeline Step 14") and the source TC-ID. Cross-references between all five files plus the sibling anonymous-product-browsing spec are listed. |
| Scenarios free from unnecessary implementation detail | Needs Review | CW-303 / CW-311 / CW-315 / CW-318 use literal substrings or DOM-shape assertions in their Then steps. This is intentional — each one pins a specific observed string or DOM artifact (the FP total, the stray quote, the mixed decimal precision, the leaked option elements). Acceptable for these specific scenarios. No CSS selectors, XPath, or `data-test` attributes anywhere. |
| No duplicate or overlapping scenarios | Pass | CW-305 and CW-307 are deliberately parallel (PD-2 has two instances) and that is the correct grain. CW-301 (post-login redirect + badge) and CW-319 (post-login redirect target only) overlap on the URL assertion; CW-319 exists as a standalone for cross-feature Q8 alignment. Acceptable but flagged. |
| No overly broad scenarios | Pass | The broadest scenarios are CW-308 (three facts about one page) and CW-310 (three facts + a four-row table about one page). Both describe one cohesive page state. |
| No overly vague scenarios | Pass | No scenario uses verbs like "looks correct" or "behaves properly". The vaguest assertion is CW-313 ("basket badge reads 0") which is intentionally cheap. |

## Issues Found

| Issue | Severity | Recommendation |
|---|---|---|
| Heavy seed coupling: CW-301 (badge=4), CW-302 (4 rows), CW-303 (`5058.46`), CW-308 (`************6208`, `2/2081`, "Bender"), CW-310 (`5058.47¤`, `0.00¤`), CW-315 (`5000¤`/`5000.00¤`). If bender's seed is regenerated with different contents, every one of these will fail in ways that look like product regressions. | High | Extract every seed-anchored value into a single `expected_seed.json` fixture loaded by the downstream automation skill. A seed-version mismatch then surfaces as a fixture mismatch, not a misleading test failure. Add a CI guard that asserts the fixture matches a `GET /api/Baskets/<id>` snapshot before running the suite. |
| Order placement (CW-312) is a state mutation that does not roll back. Running the suite repeatedly will accumulate orders on bender's account, potentially affecting future runs of CW-302 (basket=4 after re-seeding the basket) or any future "order history" tests. | High | The downstream automation skill must adopt either (a) per-run DB re-seed, or (b) rolling test accounts. This is documented in the automation candidate review's "Environment / fixture requirements" section; flagged here at review level too so it is not overlooked. |
| CW-301 and CW-319 overlap on the URL assertion. If Q8 lands and the redirect target changes, both scenarios will need to be updated and they live in different lanes (smoke vs needs-clarification). | Medium | Either consolidate CW-319 into CW-301, or document explicitly in CW-319's notes that "when Q8 lands, update both CW-301 and CW-319 in lockstep". The current notes touch this but could be more emphatic. |
| Background block in the .feature file runs the full login flow for every scenario. For a 20-scenario suite, this could be 20 logins per run — slow and chatty. | Medium | The downstream automation skill should implement a fixture-scoped JWT injection: log in once per test session, inject the JWT into `localStorage` for subsequent scenarios. The Gherkin Background can stay as written; the step definition handles caching. |
| The `Card Holder" Bender` substring in CW-311's Then step has an escaped `"`. Some Gherkin parsers handle this differently. | Low | Verify the chosen Playwright-Gherkin runner accepts the `\"` escape inside a Gherkin step. If not, use a regex match instead. |
| CW-318 asserts that the accessibility tree exposes "1" through "12" months and "2080" through "2099" years. The year range will silently age out: when Juice Shop next regenerates the `users.yml` seed (or rebuilds the card-expiry option list), the years will shift. | Medium | Assert the *count* (12 month options, 20 year options) rather than the specific year strings. The behavior being pinned is "options exposed when expander is collapsed", not the literal years. |
| CW-303 (`5058.46`), CW-310 (`5058.47¤`), and CW-315 (`5000¤` vs `5000.00¤`) describe three different decimal-precision behaviors. They make individual sense, but a single "introduce currency formatter" project change (Q9) would fix all three at once and invalidate all three locks together. | Low | This is acknowledged in Open Question Q9. Recommend that Q9 be the *first* decision because it cascades to Q1 and Q5. |
| CW-320 (IDOR) is in the spec at all. For the Juice Shop training app this is correct context-setting, but a downstream automation skill that mechanically converts every spec scenario to a test would attempt to assert an IDOR contract — which is exactly the opposite of what one wants in a real product. | Medium | The automation candidate review explicitly marks CW-320 as Do Not Automate and "do not export". Add a separator or callout in the spec itself ("Scenarios for awareness only; not for export") around CW-320 so a future skim cannot miss it. |
| Background uses `Given an anonymous user opens the login page` plus `And the user submits the seed credentials for bender`, but does not explicitly verify that the login *succeeded* before continuing. If login fails (e.g., seed rotation), scenarios will fail with confusing downstream messages. | Low | The downstream automation skill should add a `browser_wait_for` on the post-login URL (`#/search`) inside the Background's "After all" step. Automation concern, not a Gherkin concern; flagged here so the next skill picks it up. |

## Recommended Revisions

- Extract all seed-anchored values into `expected_seed.json` and have the downstream automation skill load it. The candidate fixture keys are: `basket.items[]`, `basket.total`, `basket.total_unrounded`, `address`, `card`, `delivery_options[]`, `bonus_points`.
- Decide Q9 (project-wide currency formatter) first, since it cascades to Q1 and Q5. Then Q2 (the aria-label pair). Then Q8 jointly with the anonymous-product-browsing APB-113 brand-button scenario.
- Pick an environment-reset strategy (per-run re-seed vs rolling test accounts) before automating CW-312 in CI.
- Tighten CW-318's assertion to a count of options rather than a literal year range.
- Add an "Awareness only — not for export" callout around CW-320 in the spec.
- When handing off to the automation skill, also ask it to implement JWT injection so the Background does not log in 20 times per run.

## Approval Recommendation

**Approved with Changes.**

The spec is well-structured, fully traceable, and ready to drive automation for the twelve scenarios that are not blocked on Open Questions (CW-301, CW-302, CW-304, CW-306, CW-308, CW-309, CW-310, CW-312, CW-313, CW-314). Before handing off to the automation skill, address the seed-coupling concern by introducing `expected_seed.json`, decide the environment-reset strategy for CW-312, and decide Q9 (currency formatter) so the three precision-related needs-clarification scenarios (CW-303, CW-315, plus a sibling decision in CW-310) can be promoted or retired together. The remaining `@needs-clarification` scenarios (CW-303, CW-305, CW-307, CW-311, CW-315, CW-318, CW-319) can be automated in a separate lane and re-evaluated when Q1–Q8 land. CW-316, CW-317, and CW-320 stay manual.
