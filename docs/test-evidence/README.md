# Test evidence index

The current submission record supports the upcoming **v2.0.0** release. The automated result is [final-results.txt](final-results.txt), recorded on **4 December 2026**. [Testing and verification](../testing.md) explains the environment, complete-suite coverage, self-email correction, regression results and completed manual checks for Student, Alumni and Admin. No release or tag was created by this documentation update.

## Current record

- [Final pytest output](final-results.txt): 194 passed in 117.91 seconds; exit code 0. All existing tests were run without changing application or test files.
- [Role-based manual checklist](../testing.md#manual-and-browser-testing-records): all 17 checks passed, based on user confirmation received on 4 December 2026. Specific browser/device and execution dates were not supplied; these results were not independently rerun by the documentation agent.
- [Self-email issue and regression record](../testing.md#manual-finding-and-correction-alumni-self-email-buttons): reported manual finding, implemented correction, automated evidence and user-confirmed successful manual verification.

## Historical evidence

The files below are retained as earlier development records. Their test counts, PASS labels and screenshots do not establish the final state's manual/browser behavior. Historical automated totals differ because features and tests were added over time. The previous small-suite `final-results.txt` has been replaced with the actual complete submission run above.

| Development area | Existing records |
| --- | --- |
| Original database/backend | [Database](database-results.txt), [backend](backend-results.txt) |
| Original frontend/integration | [Frontend](frontend-results.txt), [integration](integration-results.txt), [frontend integration](frontend-integration-results.txt) |
| Admin management | [Tests](admin-results.txt), [refinements](admin-refinements-results.txt), [browser checks](admin-browser-results.txt) |
| Directory and detailed profiles | [Tests](alumni-profiles-results.txt), [browser checks](alumni-profiles-browser-results.txt) |
| Compact profiles and demo enrichment | [Tests](alumni-refinement-results.txt) |
| Mentorship enhancement | [Tests](mentorship-results.txt), [browser checks](mentorship-browser-results.txt) |
| Generated-wording refresh | [Tests](demo-wording-refinement-results.txt), [saved browser checklist](demo-wording-refinement-browser-results.txt) |

The admin browser record includes an obsolete password-generation check. The current form accepts manually entered passwords. The generated-wording browser checklist duplicates the saved mentorship checklist, so it is not treated as independent proof of additional browser checks. Where a log lacks an execution date, no date is invented.

The existing PNG files and `screenshots/` directory are historical illustrations. Existing guides identify the fictional fixture screenshots; no new screenshots were captured during the final documentation review. Images may predate the role-based contact-action correction.

For future evidence, use isolated fictional records, avoid actual credentials or personal contact details, and record the test date, environment, expected result, observed result and actual command. A planned checklist item must not be labeled PASS until executed.
