# Mentorship requests and private contact sharing

This guide describes the mentorship workflow for the upcoming v2.0.0 release, including the alumni self-email correction. Setup is in the [README](../README.md); actual test results, manual records and regression details are in [Testing and verification](testing.md).

## Student requests

Students choose one of eight purposes: Career Guidance, Internship Preparation, Placement Preparation, Interview Preparation, Higher Studies, Technical Guidance, Entrepreneurship or Other. A message of 1-500 characters is required. Directory/profile dialogs show the counter, validate input and retain duplicate and CSRF protections. A standard profile form is also available without JavaScript.

My Requests and Received Requests offer All Requests, Pending, Accepted and Rejected filters with counts and empty states. Alumni see the student's name, available department/batch, purpose, original message and request date.

## Acceptance and contact sharing

Only the receiving active alumnus can answer a pending request. Accept Request opens a dialog requiring at least one selected method: email, WhatsApp or LinkedIn. Every selected field must be valid; unselected fields are discarded. An optional mentor message is limited to 1,000 characters. Cancel leaves the request pending.

The privacy notice explains that contacts are shared for that mentorship request. The login email is never automatically prefilled/shared. The selected email is validated; WhatsApp requires an international number; LinkedIn requires a supported HTTPS personal-profile URL. Validation checks syntax, not ownership or reachability.

| Accepted-request view | Shared information and actions |
| --- | --- |
| Requesting student | Mentor identity, original purpose/message, available response date/message, selected contact values and View Alumni Profile. Shared email has Copy Email/Send Email; WhatsApp has Copy/Open WhatsApp; LinkedIn has Open LinkedIn. |
| Receiving alumnus | Selected contact values, confirmation, available response message/date and privacy notice. No email copy/send, WhatsApp copy/open or LinkedIn open actions for their own shared contacts. |
| Other accounts and admin monitoring | No private mentor contacts or private response messages. Admin monitoring remains read-only. |

Contact actions require both acceptance and shared details. Pending/rejected requests do not display them. Email recipients and the mentorship subject are URL-encoded. Communication takes place outside AlumniConnect; the application sends no messages.

## Decline and historical requests

Decline Request offers five optional reasons and an optional message of up to 1,000 characters. Students see the supplied reason/message, supportive text and Explore Other Mentors. Contacts are excluded from pending/rejected view data even if stale values exist in an imported database.

Older accepted requests without contacts keep their status, original message and creation date. Missing purposes are omitted. A missing-contact explanation is shown; only the receiving alumnus can add contacts once. For legacy records without a purpose, the response-date label describes when contacts were added rather than inventing an earlier acceptance date. The action cannot accept a pending request, reopen a rejection or replace already shared contacts.

## Privacy and authorization

The server checks the user's role, activation, session version, request ownership and expected status before saving. Pending requests can be answered once. Admins cannot respond on behalf of alumni.

Shared details are rendered only on the participants' authenticated request pages with `Cache-Control: no-store`. Directory/profile projections exclude them. Admin monitoring queries omit shared contacts and response messages; CSV exports contain aggregates only. Application access restrictions cannot prevent recipients copying information they receive.

## Database compatibility

Schema version 3 adds `purpose`, `acceptance_message`, `shared_methods`, `shared_email`, `shared_whatsapp`, `shared_linkedin`, `rejection_reason`, `rejection_message` and nullable `responded_at` to `mentorship_requests`. Text fields default to empty strings for historical records. Methods are stored as a comma-separated whitelist.

Initialization is transactional, checks foreign keys and is repeatable. Users, profiles, hashes, request IDs, status, messages and original dates are preserved. Back up an existing database before startup; no reset or reseeding is needed. See [admin operations](admin-management.md#database-backup-and-migration).

For older local scripts, the store's `create_request` defaults purpose to Other; the web route requires an explicit valid purpose. New demonstration acceptances use fictional mentorship email addresses, distinct from login emails. Rerunning seeds does not overwrite authored requests.

## Self-email issue and regression evidence

Manual review reported Copy Email and Send Email beside alumni members' own shared email in Received Requests. The shared template also exposed WhatsApp/LinkedIn actions. The correction wraps contact actions in a student-role condition while retaining shared values, confirmation/message, privacy rules and styling. No database or workflow change was needed.

The existing regression tests cover both roles with each individual method and all methods, plus nonaccepted requests, accepted requests without contacts, ownership and private-data exclusions. The [current regression record](testing.md#regression-record) records actual automated results; the manual checklist records successful verification of both role views based on user confirmation. No tests or application files were changed during the final documentation review.

Historical evidence: [mentorship pytest output](test-evidence/mentorship-results.txt), [browser record](test-evidence/mentorship-browser-results.txt), [accepted desktop](test-evidence/mentorship-accepted-desktop.png), [accepted mobile](test-evidence/mentorship-accepted-mobile.png) and [acceptance dialog](test-evidence/mentorship-acceptance-desktop.png). Historical browser passes do not verify the later role-button correction. The earlier browser checks stubbed external fonts and the Chart.js CDN, so they do not establish live CDN availability.

## Limitations

Clipboard access depends on browser permissions; the UI provides manual-copy fallback feedback. External apps/services determine link handling. Acceptance/decline dialogs and dashboard filtering require JavaScript and a modern browser. There is no internal messaging, email notification, scheduling or calling. Earlier accepted records may lack historical response dates.
