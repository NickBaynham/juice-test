# BDD Quality Review: Anonymous Product Browsing

## Summary

The Anonymous Product Browsing feature spec covers 17 scenarios derived from one focused MCP exploration session against OWASP Juice Shop v20.0.0. The scenarios cleanly separate uncontroversial contract checks (catalog state, pagination, modal-vs-route, search, link inventory) from four observed behaviors that need product-owner clarification (page-size anchor, brand button, close-search semantics, substring search) and one defect investigation (triple-fetch on dialog open). Every scenario has a unique ID, tags, automation priority, justified rationale, test data, and observed evidence tied to a specific step in the session report's Action Timeline.

The spec is **ready for review and partial automation**. Nine scenarios (APB-101, APB-102, APB-103, APB-104, APB-105, APB-107, APB-108, APB-109, APB-110) are clean smoke targets that can be automated immediately. Two scenarios (APB-114, APB-115) are clean regression targets. Four scenarios (APB-106, APB-111, APB-112, APB-113) lock current behavior pending Q1–Q4 and should run in a separate lane. One scenario (APB-116) is `@manual-review` and Do Not Automate pending Q5. One scenario (APB-117) is Low priority pending Q6.

## Review Results

| Check | Status | Notes |
|---|---|---|
| Scenarios are focused on one behavior | Pass | Each scenario asserts one paginator transition, one route change, one modal lifecycle, or one search semantic. APB-108 asserts four facts about a single dialog state; acceptable because they describe one cohesive view. |
| Given/When/Then steps are logically ordered | Pass | Background establishes the page-open precondition. Each scenario adds path-specific Givens only where needed. |
| Expected outcomes are clear and testable | Pass | Every Then step is concrete (visible status string, visible heading, response code, URL pattern, attribute presence). No "looks correct" or "behaves properly". |
| Assumptions are listed | Pass | Seven assumptions covering seed counts, known matching products, known badge anchors, product ID coupling, modal contract, sticky-state observed-only, and currency-symbol carry-forward. |
| Open questions are listed | Pass | Seven open questions (Q1–Q7), each tied to specific scenarios that block on it. |
| Observed vs intended behavior is separated | Pass | Scenarios that lock current observed behavior carry `@needs-clarification` and explicit rationale. Behaviors with clear intent are not so tagged. |
| Potential defects are identified | Pass | Five potential defects (PD-1 through PD-5) called out with severity and traceability to scenarios. |
| Test data is identified | Pass | Every scenario has a Test Data table or an explicit "Not applicable" with reason. Seed-coupled values (46 products, specific product names, specific badge strings) are flagged in the data table. |
| Automation priority is justified | Pass | Each scenario has a one-line Priority Rationale. Automation candidate review elaborates with risks and suite assembly. |
| Traceability is preserved | Pass | Every scenario appears in the matrix with a specific source-step reference and the original session TC-ID. Cross-references between all five files are listed. |
| Scenarios free from unnecessary implementation detail | Pass | The only implementation-leaning reference is `mat-dialog-container` in APB-107 and APB-109, which is the most user-meaningful name available for the dialog overlay. No CSS selectors, XPath, or `data-test` attributes. |
| No duplicate or overlapping scenarios | Pass | APB-110 (URL + heading) and APB-111 (substring match) split the search behavior intentionally: one is route, the other is semantics. APB-113 (brand reset) and APB-117 (same-route preservation) are intentionally contrasting. |
| No overly broad scenarios | Pass | The broadest scenarios are APB-110 (three assertions on a single search submit) and APB-113 (three assertions on a single brand click). Both describe one user action with one cohesive state transition. |
| No overly vague scenarios | Pass | No scenario uses verbs like "looks correct" or "behaves properly". |

## Issues Found

| Issue | Severity | Recommendation |
|---|---|---|
| Several scenarios are tightly seed-coupled (APB-101 asserts `46` products; APB-108 names Apple Juice; APB-110 / APB-111 rely on the "apple" matches; APB-115 names three specific products). If the seed is regenerated with different content, these scenarios will fail in ways that look like product regressions. | Medium | Extract seed-anchored facts into a single JSON fixture (`expected_seed.json`) keyed by version. The downstream automation skill should load this fixture instead of hard-coding values. A seed-version mismatch then surfaces as a fixture mismatch, not a misleading test failure. |
| APB-114 ("no sort or filter UI") is an absence-of-feature assertion. If sort or filter is added intentionally, the test will fail on a *successful* product change. | Medium | Tag as `@absence-of-feature` and document the retire-or-invert plan in the scenario notes (already done). The downstream automation skill should be conservative about how often this scenario is included in PR smoke runs — nightly only is probably enough. |
| APB-103 names "Woodruff Syrup 'Forest Master X-Treme'" as the last product in the seed. Hardcoding this is a magnet for seed drift. | Low | The scenario already asserts `46 – 46 of 46` and `1 card` as primary assertions; the product name is an optional anchor. Recommendation: keep the name in Test Data as an "optional anchor" and assert it only when present (`if exists`), so a seed change does not break the scenario but a name regression in a stable seed still surfaces. |
| APB-116 (triple fetch) is in the spec but Do Not Automate with status Needs Clarification. Without Q5 resolution it will sit in `@manual-review` indefinitely. | Low | Decide Q5 within the next sprint. If "one fetch is intended", flip the assertion and promote to High. If "three is acceptable", retire APB-116. |
| Background uses `Given an anonymous user opens the Juice Shop landing page` with no explicit verification step. If the page-load is slow or the first DOM read happens before the catalog renders, scenarios will fail with confusing messages. | Low | The downstream automation skill should add a `browser_wait_for` on the "All Products" heading inside the Background. Automation concern, not a Gherkin concern; flagged here so the next skill in the chain picks it up. |
| Scenario Outlines use inline-quoted placeholders like `"<starting_window>"` and `"<field>"` in step text. Most modern Gherkin runners accept this, but older Cucumber-JVM versions require the placeholder to be in the table only. | Low | Verify the chosen Playwright-Gherkin runner accepts inline-quoted placeholders; if not, the downstream skill should refactor to keep the placeholders out of the step text. |
| APB-106 (items-per-page anchor) and APB-117 (same-route navigation preserves catalog state) are conceptually adjacent (both about catalog-state stickiness) but pinned by different open questions (Q3 and Q6). If Q3 and Q6 resolve to incompatible product directions, the two scenarios may need to be reconciled. | Low | Resolve Q3 and Q6 together rather than separately. The product owner is likely making one "how sticky is the catalog state" decision that fans out to both. |

## Recommended Revisions

- Extract seed-anchored values (`46`, specific product names, badge strings, apple-search result set) into `expected_seed.json` and load it as a fixture in the downstream automation skill.
- Decide Q1–Q6 in the next product review cycle. Q3 + Q6 should be decided together because they describe the same broader concern (catalog stickiness).
- When handing off to the automation skill, ask it to add a `browser_wait_for` on the "All Products" heading inside the Background so all scenarios start from a guaranteed-rendered state.
- Plan APB-103's product-name assertion as optional-anchor-style so a seed change does not produce a noisy failure.

## Approval Recommendation

**Approved with Changes.**

The spec is well-structured, fully traceable, and ready to drive automation for the eleven scenarios that are not blocked on Open Questions (nine smoke + APB-114 + APB-115). Before handing off to the automation skill, address the seed-coupling concern (introduce `expected_seed.json`) and decide at least Q3 and Q6 so APB-106 and APB-117 can be promoted or retired. The remaining `@needs-clarification` scenarios (APB-111, APB-112, APB-113) can be automated in a separate lane and re-evaluated when their respective Open Questions land. APB-116 stays manual until Q5 is decided.
