# BDD Quality Review: Login Validation

## Summary

The Login Validation feature spec covers 14 scenarios derived from one focused MCP exploration session against OWASP Juice Shop v20.0.0. The scenarios separate uncontroversial contract checks (initial state, required-field errors, generic auth-failure message, link targets, visibility toggle) from observed behaviors that need product-owner clarification (no client-side email format validation, no password minimum length, missing `aria-invalid`, generic text input, unhandled console line). Every scenario has a unique ID, tags, automation priority, justified rationale, test data, and observed evidence tied to a specific step in the session report's Action Timeline.

The spec is **ready for review and partial automation**. Eight scenarios (LV-203, LV-204, LV-208, LV-209, LV-210, LV-211, LV-213, LV-214) are clean lock-current-behavior contracts that can be automated immediately. Four scenarios (LV-201, LV-202, LV-205, LV-206) are tagged `@needs-clarification` and should run in a separate lane until the corresponding Open Questions are resolved. One scenario (LV-207) is `@manual-review` and Do Not Automate pending Q6.

## Review Results

| Check | Status | Notes |
|---|---|---|
| Scenarios are focused on one behavior | Pass | Every scenario asserts a single behavior. LV-211 covers two clicks of the same toggle but they are inverse halves of one contract; splitting them would obscure the symmetry. |
| Given/When/Then steps are logically ordered | Pass | Background establishes the page-open precondition. Each scenario adds field-level Givens only where needed. |
| Expected outcomes are clear and testable | Pass | Every Then step is concrete (visible message text, URL, response code, attribute presence). No "looks correct" or "works as expected". |
| Assumptions are listed | Pass | Five assumptions covering test-account expectations, intentional CTF posture, what counts as user-facing assertion, anonymous-session baseline, and rate-limit non-assumption. |
| Open questions are listed | Pass | Six open questions (Q1–Q6), each tied to specific scenarios that block on it. |
| Observed vs intended behavior is separated | Pass | Scenarios that lock current observed behavior carry `@needs-clarification` and explicit rationale ("locks current behavior until Open Question Qn"). Behaviors with clear intent (LV-204, LV-208, LV-209, LV-210, LV-211) are not so tagged. |
| Potential defects are identified | Pass | Three potential defects (PD-1 accessibility, PD-2 mobile UX, PD-3 console noise) called out with severity and traceability to scenarios. |
| Test data is identified | Pass | Every scenario has a Test Data table or an explicit "Not applicable" with reason. No invented values; all match the exploration session report. |
| Automation priority is justified | Pass | Each scenario has a one-line Priority Rationale. Automation candidate review elaborates with risks and suite assembly. |
| Traceability is preserved | Pass | Every scenario appears in the matrix with a specific source-step reference (e.g. "Action Timeline Step 9"). Cross-references between all five files are listed. |
| Scenarios free from unnecessary implementation detail | Needs Review | LV-205 references `aria-invalid` directly. This is intentional — the assertion is about an accessibility attribute — but is the one place where implementation detail surfaces in the Then step. Acceptable for this specific scenario; should not be templated elsewhere. |
| No duplicate or overlapping scenarios | Pass | LV-203 (required-field error) is a Scenario Outline that covers both Email and Password — appropriate use of the outline. LV-209 (URL stays at #/login) and LV-210 (POST/401) split UI and API observations of the same submit click on purpose. |
| No overly broad scenarios | Pass | The broadest scenario is LV-211 (visibility toggle, both directions). All others assert a single state transition or DOM property. |
| No overly vague scenarios | Pass | No scenario uses verbs like "looks correct" or "behaves properly". |

## Issues Found

| Issue | Severity | Recommendation |
|---|---|---|
| LV-207 (console error on 401) is in the spec but marked Do Not Automate with status Needs Clarification. Without Q6 resolution, this scenario will sit in `@manual-review` indefinitely. | Low | Decide Q6 within the next sprint. If "current behavior is fine", retire LV-207 from the spec and document the behavior in the session report only. If "console must be clean on auth failure", flip the assertion to negative and promote to High. |
| LV-201 examples table contains `tester@example.com`. That value is *also* used as the unregistered-account credential in LV-208 / LV-209 / LV-210. A future tester could create an account at that address and silently turn the negative-path scenarios into a happy-path. | Medium | Either reserve `tester@example.com` explicitly as a "must remain unregistered" test fixture in the project, or rotate the unregistered-credential value in LV-208/209/210 to a uniquely-generated email per run (`tester+{uuid}@example.com`). The example value in LV-201 can stay because it is only used for client-side format validation. |
| LV-205 (aria-invalid) and LV-201 (no email format validation) are both tagged `@needs-clarification`, but if Q1 resolves to "add real email validation", LV-205's a11y assertion becomes more complicated — the email field will gain real invalid states and would actually need `aria-invalid` wired. | Low | Decide Q1 before Q3 to avoid rework. The Open Questions ordering in the spec already lists Q1 ahead of Q3; this issue exists in case the order is changed later. |
| Background uses a plain "Given an anonymous user opens the login page" with no explicit verification step. If page-load is slow or the initial DOM read happens before the form renders, scenarios will fail with confusing messages. | Low | The downstream automation step (when this hands off to `agentic-playwright-automation`) should add a `browser_wait_for` on the page heading "Login" inside the Background. This is an automation concern, not a Gherkin concern; flagged here so the next skill in the chain picks it up. |
| Scenario Outlines in the `.feature` file use unquoted `<field>` placeholders inside step text like `the user focuses the "<field>" field`. This is correct Gherkin but some parsers (notably older Cucumber-JVM) require the placeholder to be in the table only. | Low | Verify the chosen Playwright-Gherkin runner accepts inline-quoted placeholders. If not, refactor to keep the field name out of the step text and disambiguate via Examples-driven step definitions in the downstream skill. |

## Recommended Revisions

- Resolve Q6 within one sprint and either flip LV-207 to a real assertion or retire it.
- Rotate the unregistered-credential email per-run in LV-208 / LV-209 / LV-210 to insulate against a future account creation at `tester@example.com`.
- When handing off to the automation skill, ask it to add a `browser_wait_for` on the "Login" heading inside the Background so all scenarios start from a guaranteed-rendered state.
- Re-review the spec after Q1 resolves; if format validation is added, LV-201 and LV-206 flip behavior, and LV-205 may need its assertion inverted.

## Approval Recommendation

**Approved with Changes.**

The spec is well-structured, fully traceable, and ready to drive automation for the eight scenarios that are not blocked on Open Questions. Before handing off to the automation skill, resolve the credential-fixture concern (rotate `tester@example.com` in the negative-path scenarios) and decide Q6 to either firm up or retire LV-207. The remaining `@needs-clarification` scenarios (LV-201, LV-202, LV-205, LV-206) can be automated in a separate lane and re-evaluated when their respective Open Questions land.
