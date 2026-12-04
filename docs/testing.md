# Testing and verification

Final documentation review: **4 December 2026 (Asia/Calcutta)**. This is the current submission record for the upcoming **v2.0.0** release. Manual testing completion was confirmed by the user on the same date. Earlier feature-stage logs are retained in the [evidence index](test-evidence/README.md); their totals and browser results describe earlier states. This documentation update does not create a release or tag.

## Complete automated test run

| Item | Actual result |
| --- | --- |
| Command | `.venv\Scripts\python.exe -m pytest -q --basetemp=instance/pytest-final-docs-20261204 -p no:cacheprovider --tb=short` |
| Environment | Windows; Python 3.14.6, Flask 3.1.3, pytest 9.2.0; existing project virtual environment |
| Result | **194 passed in 117.91 seconds (0:01:57)** |
| Failures, errors, skips | None reported |
| Process exit code | 0 |
| Evidence | [Actual pytest output](test-evidence/final-results.txt) |

The preceding contact-action correction also completed with 194 passing tests (219.01 seconds). The final documentation review reran the suite and confirmed the same count. Runtime varies by environment. Application code, database structure, website design and test files were not edited during this documentation review.

`pytest.ini` discovers the project's `tests/` directory. The command ran the entire suite without `-k`, `-m` or individual test-file selection. The temporary directory and disabled cache work around the workspace's system-directory restrictions; they do not skip tests. Tests use temporary fixture databases rather than the working application's records.

For normal local use, run `python -m pytest -q` in the activated virtual environment. If using `--basetemp`, select a fresh directory containing only disposable test data, as pytest removes an existing base directory. GitHub Actions uses Python 3.12 and runs the full suite on pushes and pull requests; no new remote workflow execution is claimed here.

## Automated coverage

| Existing test file | Coverage |
| --- | --- |
| `test_smoke.py`, `test_frontend.py` | Homepage and basic template/form rendering |
| `test_db.py` | Database validation, search, mentorship tracking and reports |
| `test_routes.py`, `test_integration.py` | Registration/login, validation, end-to-end request flow and CSRF protection |
| `test_admin.py` | Role access, alumni creation/editing, account activation, password/session handling, reports, migrations and seed preservation |
| `test_alumni_profiles.py` | Directory filters, keyword matching, seven profile sections, editing permissions, URL safety, private-data exclusion and request submission |
| `test_demo_enhancement.py` | Read-only previews, conservative seed recognition, preserved authored data, transactional updates and generated-wording refresh |
| `test_mentorship_enhancements.py` | Required purpose, accepted/rejected workflows, explicit contact sharing, ownership/privacy, legacy requests, role navigation and contact-action regression |

These are automated checks, including Flask test-client rendering. They do not establish that clipboard access, responsive layouts, JavaScript focus, external apps or live hosting work in a particular browser/device.

## Manual and browser testing records

**All manual testing completed successfully, as confirmed by the user on 4 December 2026.** The 17 checks below cover Student, Alumni, Admin and shared behavior, and are recorded as **Passed (user-confirmed)**. This includes the student contact actions and the absence of self-contact actions on the alumni Received Requests page.

The source of these results is the user's completion confirmation. The documentation agent did not independently rerun the browser checks. The tester name, specific browser/device, exact execution dates and new screenshots/logs were not supplied; the date above records receipt of confirmation. Earlier browser logs remain historical evidence and are separate from this manual sign-off.

| ID / role | Check and expected behavior | Current manual result |
| --- | --- | --- |
| S1 / Student | Register, log in and log out; registration creates students only and login opens the directory. | Passed (user-confirmed) |
| S2 / Student | Search each directory filter and combined filters; inspect suggestions, empty results and active-only alumni. | Passed (user-confirmed) |
| S3 / Student | Open all seven profile sections; check optional/empty content, keyboard/history navigation and external professional links. | Passed (user-confirmed) |
| S4 / Student | Request mentorship from directory/profile; validate required purpose, 1-500 character message, cancel and duplicate prevention. | Passed (user-confirmed) |
| S5 / Student | After acceptance with contacts, see mentor message and selected details; Copy Email/Send Email, WhatsApp copy/open and Open LinkedIn appear only for shared methods. Check clipboard feedback and link destinations. | Passed (user-confirmed) |
| S6 / Student | Pending/rejected cards reveal no contacts; a decline may show a reason/message and Explore Other Mentors. Check status filters and counts. | Passed (user-confirmed) |
| A1 / Alumni | Log in to profile editor; save each section and confirm other sections and directory data remain intact. Activation controls remain admin-only. | Passed (user-confirmed) |
| A2 / Alumni | Received Requests shows student identity, available academic information, purpose, original message and date. | Passed (user-confirmed) |
| A3 / Alumni | Acceptance requires valid selected contact methods; cancel leaves status pending; confirmation shares only selected fields. Login email is not prefilled. | Passed (user-confirmed) |
| A4 / Alumni | After acceptance, shared details and confirmation/message remain visible, with no Copy Email, Send Email, WhatsApp copy/open or Open LinkedIn actions. | Passed (user-confirmed) |
| A5 / Alumni | Decline with/without an optional reason/message; check status filters. For an older accepted request without contacts, only its receiving alumnus can add them once. | Passed (user-confirmed) |
| D1 / Admin | Log in to `/admin/`; anonymous/student/alumni access to administration is denied. | Passed (user-confirmed) |
| D2 / Admin | Create alumni using required fields and the full wizard; check validation, preview, section edits, search and account filters. | Passed (user-confirmed) |
| D3 / Admin | Reset student/alumni passwords and deactivate/reactivate accounts; verify session revocation, directory visibility and preserved request history. | Passed (user-confirmed) |
| D4 / Admin | Monitor request statuses without decision controls or private mentor contacts; verify report counts and aggregate-only CSV. Check Settings password change. | Passed (user-confirmed) |
| X1 / All roles | Switch roles and verify navigation, own-request access, unrelated-request privacy and logout. | Passed (user-confirmed) |
| X2 / All roles | Check desktop/tablet/mobile and short viewports, dialogs, keyboard focus, sticky/scrollable menus, empty states and console errors. | Passed (user-confirmed) |

Earlier browser evidence available for reference:

- [Admin browser record, 3 December 2026](test-evidence/admin-browser-results.txt): isolated Chrome/CSRF checks. Its password-generation check is obsolete; the current UI uses manual passwords.
- [Directory/profile browser record, 3 December 2026](test-evidence/alumni-profiles-browser-results.txt): isolated Chrome, responsive sections, request dialog and admin checks.
- [Mentorship browser record](test-evidence/mentorship-browser-results.txt): acceptance/decline, student contacts, legacy sharing, navigation and responsive flows. The file supplies no execution date; none is inferred here.
- [Demo-wording browser record](test-evidence/demo-wording-refinement-browser-results.txt): its saved checklist duplicates the mentorship browser record. The previous guide also described encoding checks, but these are not separately evidenced by that checklist; the current encoding assertion is covered by pytest.

Existing screenshots remain historical illustrations. Manual confirmation of the alumni contact-action correction comes from the user's completion report, rather than these earlier screenshots.

## Manual finding and correction: alumni self-email buttons

**Reported finding:** during manual review, the alumni-facing Received Requests page displayed Copy Email and Send Email next to the alumnus's own shared email. The same shared template also exposed WhatsApp copy/open and LinkedIn actions to alumni. The project task supplied the finding; the original tester, browser and execution time were not recorded here.

**Correction already present:** `templates/requests.html` restricts these contact actions to `current_user.role == 'student'` inside the existing accepted-request/shared-contact section. Alumni retain the shared values, mentor message, confirmation and privacy notice. Students retain actions for the contact methods explicitly shared with them. The correction preserved authorization, privacy, request status rules, database behavior and styling.

**Current status:** resolved. The source and automated regression checks verify the correction; the user's successful manual-testing confirmation also covers both role views (S5 and A4 above).

## Regression record

The preceding correction run reproduced the defect before the fix: four alumni cases failed while the four corresponding student cases passed. After correction, the complete suite passed with 194 tests. The documentation review reran the unchanged suite with the result above.

| Existing regression check in `test_mentorship_enhancements.py` | Evidence from the final run |
| --- | --- |
| `test_shared_contact_actions_are_only_shown_to_students` | Passed for both roles with email only, WhatsApp only, LinkedIn only and all methods (8 parameterized cases). Shared details/messages remain visible; only students receive selected-method actions. |
| `test_nonaccepted_requests_never_render_contact_fields_even_with_stale_data` | Passed for pending/rejected requests; contacts and actions remain absent. |
| `test_legacy_accepted_request_can_receive_contacts_only_from_owner` | Passed; accepted requests without contacts have no contact actions, and only the receiving alumnus can add contacts. |
| `test_private_details_excluded_from_unrelated_pages_admin_and_exports` | Passed; other accounts, directory/profile pages, admin monitoring and exports exclude private mentorship details. |
| `test_only_receiving_alumni_can_respond`, `test_invalid_acceptance_is_atomic`, repeated-response and CSRF checks | Passed; authorization, validation and request-state protections remain covered. |
| `test_email_link_encodes_recipient_and_mentorship_subject` | Passed; the student's email link preserves encoded recipient/subject and Copy Email/Send Email labels. |

No tests were added, removed or modified for this documentation task. The recorded 194-test run provides automated regression evidence. All manual checks are now passed based on the user's completion confirmation; no additional pytest or browser run was performed for this status/version update.
