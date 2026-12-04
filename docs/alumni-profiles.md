# Alumni directory and detailed profiles

The current directory and profile pages use Flask, SQLite, Jinja and browser JavaScript. See the [README](../README.md) for installation and [Testing and verification](testing.md) for current evidence and manual checks.

## Directory and profiles

The directory shows active alumni in responsive cards: three columns on large screens, two on tablets and one on mobile. Available content includes photograph/initials, designation/company, degree/department, batch, location, experience, skills and mentorship areas. Optional empty blocks are omitted and action buttons align within each row.

Filters cover name, industry, skills/expertise (including tools), company, designation, department, graduation year and mentorship interest. Suggestions score ordinary keyword matches across professional fields, ignore stop words and use deterministic ties. Other filters constrain suggestions. This is Python/SQLite matching, not an AI recommendation service.

Further Details opens `/alumni/<id>`. The professional header displays available identity information, links, request status and authorized editing links. Exactly seven sections are available:

1. Overview
2. Education
3. Work Experience
4. Skills & Expertise
5. Professional Highlights (certifications, achievements and projects)
6. Mentorship Areas
7. Professional Links

The desktop section navigation is sticky and scrollable on short viewports; mobile uses horizontal navigation. JavaScript switches panels while retaining the header. Keyboard arrows, Home/End, browser history and direct section URLs are supported. Without JavaScript, section links reload the selected panel. Missing data has an empty state; the application does not invent experience, proficiency scores or participation statistics.

Admins and alumni use the same seven-section editing model. Optional fields include career summary, education/accomplishments, current and previous work, skills/tools, highlights, mentorship choices and external links. Saving one section preserves other sections.

## Mentorship entry points

Eligible students use Request Mentorship from a directory card or detailed profile. The dialog includes the mentor identity, required purpose, 1-500 character message, counter, Cancel and Send Request. It supports validation, Escape, focus handling, CSRF-protected asynchronous submission and status feedback. A standard profile form is available without JavaScript. Existing pending/accepted/rejected statuses replace the new-request action, and duplicates are blocked.

Acceptance, decline, private contact sharing and student-only contact actions are implemented in the current [mentorship workflow](mentorship-enhancements.md). Those contacts are shown only on the participants' request pages, never on directory cards or professional profiles.

## Permissions and privacy

Signed-in active students, alumni and admins can browse the directory and active profiles. Anonymous access is denied. Inactive alumni are excluded from searches/suggestions; direct profiles return not found to other members, while admins can preview them. Alumni edit their own profile only; admins use the admin editor. Only admins control activation.

`public_profile` explicitly allows professional fields and excludes login email, password hashes, session versions and unknown/private fields. Shared mentorship contacts are also excluded. Jinja autoescaping and browser text nodes prevent stored text from being treated as HTML.

External URLs are checked when saved and read. Only valid HTTP(S) links are displayed; unsafe imported links are omitted. External anchors use `noopener noreferrer`, and images use a no-referrer policy with initials on failure. Supplied professional links may be visible to signed-in members and are distinct from request-private contact details.

## Existing records and demonstration data

Optional structured content is stored in the existing `alumni_profiles.details` JSON column; searchable values remain relational and take precedence on read. Current schema version 3 also supports mentorship sharing. No separate directory-specific migration is required beyond normal application initialization.

Do not reset the database to use these pages. Existing profiles show their stored values and honest empty states. Update them through the authorized editor. Seeds create missing fictional accounts without overwriting existing profiles. The separate [demo maintenance tool](demo-profile-enhancement.md) can conservatively fill missing data or refresh exact earlier generated wording after a preview.

## Verification and limitations

Current automated results and the completed manual checklist, passed according to user confirmation, are centralized in [Testing and verification](testing.md). Tests cover filters, matching, optional content, section rendering, editing permissions, inactive accounts, URL safety, private-data exclusion, CSRF and duplicate requests.

Historical evidence: [profile pytest log](test-evidence/alumni-profiles-results.txt), [browser log](test-evidence/alumni-profiles-browser-results.txt), [desktop directory](test-evidence/alumni-directory-desktop.png), [mobile directory](test-evidence/alumni-directory-mobile.png), [desktop profile](test-evidence/alumni-profile-desktop.png), [mobile profile](test-evidence/alumni-profile-mobile.png) and [highlights](test-evidence/alumni-highlights-desktop.png). These earlier records are not new manual passes for the current state.

Search is intentionally simple and unpaginated. Dialog interactions require JavaScript/native dialog support. Remote photographs, professional links and fonts depend on their hosts; local icons/styles and fallback content remain available. Fictional seed profiles do not represent verified alumni or real professional identities.
