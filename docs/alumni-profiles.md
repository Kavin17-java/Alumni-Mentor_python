# Detailed Alumni Profiles and Directory Enhancements

Feature 2 extends the existing Admin Management implementation on `feature/alumni-profiles`. It retains Flask, SQLite, Jinja, the existing account model and the existing mentorship request lifecycle. No new database migration or runtime dependency is required.

## Delivered behavior

- A new alumni directory with a navy hero, white cards, blue/violet accents, Inter typography and local SVG icons. Cards show initials or photographs, designation/company, degree/department, batch, location, stored experience, skills and mentorship areas. Buttons align at the bottom; layouts use three columns on large screens, two on tablets and one on mobile.
- Further Details opens `/alumni/<id>` as a separate page with a cover banner, professional header, available LinkedIn and other link buttons, request status and authorized editing links.
- Exactly seven sections: Overview, Education, Work Experience, Skills & Expertise, Professional Highlights, Mentorship Areas and Professional Links. The header remains in place while JavaScript changes the content panel. Navigation supports keyboard arrows, Home/End, direct section URLs and browser Back/Forward. Mobile uses compact, horizontally scrollable tabs.
- The same links work without JavaScript using `?section=overview|education|work|skills|highlights|mentorship|links`. Only the selected panel is visible. Overview contains facts supported by stored data; there are no invented proficiency percentages or participation statistics.
- Name, industry, skills/expertise, company, designation, department, batch and mentorship-interest filters. Skill search includes stored tools. Suggestions score keyword matches across skills, tools, mentorship areas, industry, role, company, department, biography and career summary. Other filters constrain suggestions too. Stop words are ignored, ties are deterministic, and matching remains ordinary Python/SQLite logic.
- A shared native HTML dialog replaces the permanent message textarea on every directory card. It displays mentor identity, designation/company, a 500-character message field, counter, cancellation and submission. It supports Escape, focus containment/return, feedback and safe asynchronous submission to the existing `/requests/new` endpoint. Pending, accepted and rejected requests appear in place of a new-request button. No duplicate requests are allowed.
- Education cards, employment timelines, skill/tool badges, optional certification/achievement/project cards, mentorship-area cards and external professional-link cards. Empty highlight subsections and empty links are omitted; entirely empty sections have helpful states.
- Existing seven-section editing is reused for admins and alumni. New optional fields are available through the existing forms: career summary, educational accomplishments, current-role start year/location/responsibilities, tools, previous-job location, certification issuer/year/link, achievement year and project technologies/link.
- Expanded fictional seed profiles demonstrate all seven sections. Profiles use initials; reserved `example.com` links identify fictional resources. The seed does not fabricate real LinkedIn profiles. Repeated execution never enriches or overwrites an existing account/profile and never alters existing mentorship history.

## Permissions, privacy and safety

The directory and active professional profiles are readable by signed-in, active students, alumni and administrators. Anonymous users receive HTTP 403, preserving authenticated access. Inactive alumni are excluded from searches and mentor suggestions; direct URLs return HTTP 404 to other members. Administrators can preview inactive profiles. An inactive account cannot use its own old session to bypass these rules.

Students alone can request mentorship. Alumni can edit only their own profile using `/profile`; administrators can edit any alumnus through `/admin/alumni/<id>/edit`. Student or other-alumnus attempts to use these routes remain blocked by server authorization. Only administrators control activation.

The professional-view projection explicitly allows professional fields and excludes login emails, password hashes, session versions, arbitrary contact fields and unknown nested fields. This filtered data is used for cards and the dedicated profile page. Jinja autoescaping and DOM text nodes prevent profile text from being interpreted as HTML.

External URLs are checked on save and on display, including pre-existing or imported data. Only HTTP(S) destinations with a hostname are allowed. Credentials in URLs, control characters, whitespace, backslashes, malformed ports and unsafe schemes are rejected. Unsafe links are omitted. External anchors use `target="_blank" rel="noopener noreferrer"` and photos use a no-referrer policy with initials on load failure.

The standard request form POST still redirects to the existing Requests page. The modal adds an optional JSON response when `X-Requested-With: XMLHttpRequest` is supplied; it shares the same validation, CSRF check, student authorization and database operation. This header grants no permissions. Acceptance/rejection remains the existing alumni-owned workflow. Private contact sharing, rejection reasons, new acceptance messages and internal messaging are outside this feature.

The subsequent compact-layout refinement and separate missing-data enhancer are documented in [demo-profile-enhancement.md](demo-profile-enhancement.md).

## Database and existing records

The schema and migration files are unchanged. Optional details and nested entries use the existing `alumni_profiles.details` JSON column. Relational fields continue to support indexed account access and parameterized filtering. Existing IDs, credentials, profiles and requests are preserved. Account/search columns take precedence over JSON values when reading a profile.

Do not reset or delete a database to use this feature. Existing profiles immediately use the new presentation with empty states for missing information. To enrich them, use the existing authorized profile editor. Rerunning the seed intentionally does not add missing detail to an existing email address. To fill only missing information on conservatively recognized fictional seed records, use the separate `python enhance_demo_profiles.py` preview and `python enhance_demo_profiles.py --apply` command. The recognition and preservation rules are in the enhancement guide.

## Local website testing

From the project directory in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000/login` and use an existing account. Students land in the directory. Alumni retain their existing profile editor; administrators retain their existing portal. Both can also browse `/directory`. The Edit Profile and Edit Section buttons lead to existing routes.

For a separate fictional demonstration database, without changing your existing database:

```powershell
$env:DATABASE_PATH = "$PWD\instance\alumni-profiles-demo.db"
python seed_expanded.py
python app.py
```

Sign in as the fictional `student@example.com` with the documented demo password `DemoPass123`. The main demo student's account has no seeded requests, so you can demonstrate sending one. Open Asha Kumar's Further Details page to explore a complete profile. Only run the seed in a fictional demo environment. Use a fresh demo database path if you want to see the expanded data rather than previously seeded records. Stop the server and remove the `DATABASE_PATH` environment override to return to your normal installation. If activation is unavailable, use `.\.venv\Scripts\python.exe` in place of `python`.

Administrator setup still uses the existing secure hidden prompt:

```powershell
python -m flask --app app create-admin --email admin@example.com --name "Administrator"
```

Use your own email and password for a real installation. No admin password is seeded, generated by the UI, committed or exposed. The previously removed Generate Secure Password feature remains absent. No Render configuration changes are required beyond the existing persistent SQLite and secret settings documented in [admin-management.md](admin-management.md).

## Automated and browser verification

Run the full suite with:

```powershell
python -m pytest -v
```

The suite includes the 47 existing tests and 48 new cases in `tests/test_alumni_profiles.py`. It covers card/profile rendering, all filters and sections, optional fields, active/inactive access, admin and alumni editing, safe URLs, HTML escaping, professional-data privacy, CSRF/duplicates/statuses, existing mentorship decisions and seed preservation. No existing assertions were weakened.

Actual complete run: **95 passed in 70.00 seconds (0:01:10)**. Full output: [alumni-profiles-results.txt](test-evidence/alumni-profiles-results.txt). Browser verification passed with no JavaScript errors.

In the workspace sandbox, pytest's normal temporary folder is inaccessible. The recorded command used the existing virtual environment and these local temporary/cache paths without omitting tests:

```powershell
$env:PATH = "$PWD\.venv\Scripts;$env:PATH"
$env:PYTEST_ADDOPTS = '--basetemp=instance/pytest-alumni-final -o cache_dir=instance/pytest-cache'
python -m pytest -v
```

Headless Chrome checks use an isolated fictional database, actual Flask HTTP routes and CSRF protection. They cover 1440px desktop, 820px tablet, 390px mobile and narrow 320px layout; card alignment; broken-photo initials; section switching without document requests; selected-panel exclusivity; keyboard/history navigation; safe links; dialog focus/Escape, counter and validation; submission without leaving the directory; status feedback; no-JavaScript section navigation; and admin regression. Temporary Playwright tooling under ignored `instance/` is not an app dependency. `static/network.js` also passes `node --check`; Node is a verification tool only.

Browser evidence and screenshots:

- [Browser verification record](test-evidence/alumni-profiles-browser-results.txt)
- [Desktop directory](test-evidence/alumni-directory-desktop.png)
- [Mobile directory](test-evidence/alumni-directory-mobile.png)
- [Desktop profile](test-evidence/alumni-profile-desktop.png)
- [Mobile profile](test-evidence/alumni-profile-mobile.png)
- [Professional highlights](test-evidence/alumni-highlights-desktop.png)
- [Mentorship dialog](test-evidence/alumni-mentorship-modal.png)

All screenshot data is fictional. The illustrated LinkedIn/GitHub buttons point to reserved `example.com/demo/` resources in the isolated browser fixture rather than real-person profiles.

## Manual testing checklist

- [ ] Sign in as a student. Confirm only active alumni appear and the initial directory has aligned three-column cards on desktop, two columns on tablet and one column on mobile.
- [ ] Check photograph URLs, initials without a photo, and initials after a broken photo. Check cards with short/long optional content and accounts with only a name.
- [ ] Filter separately and in combination by name, industry, skill/tool, company, designation, department and batch. Search mentorship interests such as Python, higher studies or internship preparation. Verify the result count, suggestions, Clear Filters and empty-result states.
- [ ] Open Further Details. Verify the separate URL, persistent header, available professional links, Batch of YYYY wording and Back to Alumni Directory link.
- [ ] Visit each of the seven sections. Verify one active highlight and one visible panel; the header should remain unchanged. Test arrows, Home/End, Tab, Enter, Space, browser Back/Forward and direct section URLs.
- [ ] On mobile, scroll the compact section navigation and verify that all seven choices remain accessible. Test the layout at 320px as well as tablet/desktop widths.
- [ ] Check the work timeline, qualifications, tools and all three highlights subsections. Verify missing highlight subsections and links are hidden, and entirely empty sections show useful messages.
- [ ] Check that external links open safely in a new tab, unsafe URLs are rejected or hidden, and no login emails, password hashes or private contact fields appear in the HTML.
- [ ] Open Request Mentorship from a card and a profile. Check mentor identity, autofocus, character counter, whitespace/length validation, Cancel, Escape, focus return and keyboard focus containment.
- [ ] Send a request. Confirm success feedback, no page navigation during modal submission, pending status and duplicate prevention. Reload the directory/profile and confirm the status persists. Verify accepted/rejected statuses from the existing alumni-owned workflow.
- [ ] Attempt direct access to an inactive profile as a student and another alumnus; expect not found. Verify an administrator can preview it and no request action appears.
- [ ] Edit a section as the owning alumnus and as an administrator. Confirm the directory/profile immediately reflects the saved values. Verify students and other alumni cannot edit, and account visibility controls remain admin-only.
- [ ] Run the expanded seed twice on a demo database after changing a profile. Verify the saved change and existing mentorship history are preserved.
- [ ] Check the existing admin overview, account management, password reset/settings, reports and logout. Confirm there is no Generate Secure Password button.

## Remaining limitations

- No private contact-sharing workflow, new acceptance/rejection workflow or messaging is introduced, as requested.
- Directory results and keyword matching are intentionally simple and unpaginated for the academic project. This can be revisited for a much larger network.
- The enhanced dialog needs a browser supporting native HTML dialog and JavaScript. With JavaScript disabled, profile section links reload the selected section and a normal mentorship form is available on an eligible profile. Cards do not contain permanent message inputs.
- External photographs depend on their host and fall back to initials. Inter loads from Google Fonts with system-font fallbacks. Icons, styles and interaction code are served locally.
- Existing optional data is never invented. Profiles without added details show honest empty states; existing demo accounts are not overwritten by the seed.

## Complete file inventory

Modified files:

```text
db.py
profiles.py
routes.py
seed_expanded.py
templates/directory.html
templates/profile_fields.html
README.md
docs/contract.md
```

New application and test files:

```text
static/network.css
static/network.js
static/network-icons.svg
templates/network_base.html
templates/network_macros.html
templates/alumni_detail.html
templates/mentorship_modal.html
tests/test_alumni_profiles.py
```

New documentation and evidence:

```text
docs/alumni-profiles.md
docs/test-evidence/alumni-profiles-results.txt
docs/test-evidence/alumni-profiles-browser-results.txt
docs/test-evidence/alumni-directory-desktop.png
docs/test-evidence/alumni-directory-mobile.png
docs/test-evidence/alumni-profile-desktop.png
docs/test-evidence/alumni-profile-mobile.png
docs/test-evidence/alumni-highlights-desktop.png
docs/test-evidence/alumni-mentorship-modal.png
```

The database, temporary browser runner, tooling and original browser captures remain under ignored `instance/`. Existing admin templates, admin styling, authentication and database migrations are retained. No commit, push, merge or deployment is performed by this implementation.
