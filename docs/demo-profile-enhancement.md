# Compact profiles and safe demo enhancement

The existing Feature 2 pages retain their design and interactions. Directory cards now size to their content, hide unavailable optional blocks and use an outlined Further Details button. Cards stretch within each row and their action buttons stay at the bottom. The profile cover/header are smaller, section panels have no minimum height, secondary text is darker, and the seven-section navigation sticks while longer content scrolls. On short desktop viewports the sidebar itself can scroll; mobile retains the compact horizontal tabs. LinkedIn remains prominent when a valid supplied link exists.

The mentorship dialog has less padding and a shorter initial message field, while preserving validation, counter, CSRF, cancellation, keyboard focus and submission. It keeps viewport-constrained scrolling on smaller displays.

Browser measurement with the same fictional profile at desktop width: **533px → 396px card height (25.7% reduction)**. The complete dialog measured **479px** at **1366×768**, with Cancel and Send Request visible without internal scrolling. Desktop/tablet/mobile, keyboard section navigation, sticky sidebar behavior, real CSRF request submission and admin regression checks passed with no JavaScript errors.

## Enhance existing fictional seed profiles

This is a separate command; normal startup and existing seed scripts do not run it. From the project root, first preview:

```powershell
.venv\Scripts\python.exe enhance_demo_profiles.py
```

Apply the missing professional information:

```powershell
.venv\Scripts\python.exe enhance_demo_profiles.py --apply
```

The command uses `DATABASE_PATH` when set, otherwise the existing `instance/alumni.db`. To choose a particular existing file:

```powershell
.venv\Scripts\python.exe enhance_demo_profiles.py --database "instance/alumni.db" --apply
```

With an activated virtual environment, `python` can replace `.venv\Scripts\python.exe`. Restarting Flask is unnecessary; refresh the directory or profile to see the saved fields.

The enhancer adds varied fictional biographies, career summaries, university/degree/department, companies/designations, locations, experience, technical skills/tools, previous employment, certifications, achievements, projects, mentorship areas and reserved `example.com` portfolio/resources. The examples span software, finance, healthcare, management, data science and cybersecurity. Existing profile editing forms still accept valid professional links. The enhancer does not invent LinkedIn or GitHub identities.

## Recognition and preservation rules

`demo_profiles.py` lists the 15 known seed alumni identities and their historical names from `seed.py` and `seed_expanded.py`. Recognition requires all of the following:

- A listed seed email and its exact canonical or historical seed name.
- An alumni account with an existing alumni profile.
- A password hash matching the already-published fictional seed password. The hash is checked, never changed or printed.
- Existing industry and batch matching the original seed values, when those fields are populated.

Accounts outside these rules are skipped. In particular, renamed records, changed demo passwords, non-alumni roles, unknown emails and conflicting original industry/batch data are not modified. Use the existing profile editing forms for such accounts; there is no force option that bypasses recognition. The old schema has no seed-origin marker, so this is intentionally conservative fingerprint recognition rather than a claim of provenance for an exact manually recreated copy of a seed identity. Review the preview before applying.

Only `NULL`, whitespace-only text, empty lists and empty dictionaries count as missing. Zero years of experience is valid and remains unchanged. A nonempty collection is preserved as a whole, including any partially completed entry; the command does not append fictional items into an authored list. If expertise already exists but the skills list is missing, the new list reflects that expertise. Existing skills can likewise supply missing expertise.

The command never changes identity, passwords, activation status, registration dates, sessions or mentorship requests. It never creates accounts, profiles or databases, runs migrations, resets tables, or replaces nonempty professional fields. Unknown JSON fields and supplied professional links remain intact. Preview opens the database read-only. Apply takes a write transaction before reading, so concurrent edits cannot be overwritten between the missing-field check and update. A failure rolls the transaction back. Repeating a successful apply has no further effect unless another field is subsequently missing.

The application database was not enhanced as part of implementation. Tests and browser checks used isolated fictional databases; run the command above against your chosen database when desired.

## Verification and evidence

The full pytest suite includes the original 95 tests plus 13 tests covering the enhancement command. The new cases verify read-only preview, repeatability, manual/ambiguous account exclusion, preserved nonempty/zero/collection values, credential/status/history preservation, expertise consistency, transaction rollback and complete varied fictional examples.

Actual complete suite: **108 passed in 60.67 seconds (0:01:00)** using `python -m pytest -v`. Test output: [alumni-refinement-results.txt](test-evidence/alumni-refinement-results.txt). The workspace run used `PYTEST_ADDOPTS='--basetemp=instance/pytest-profile-refinement-final -o cache_dir=instance/pytest-cache'` to keep temporary files within the writable workspace; all tests were collected.

Screenshots: [directory](test-evidence/alumni-refined-directory.png), [profile](test-evidence/alumni-refined-profile.png), [mobile profile](test-evidence/alumni-refined-mobile.png), [laptop dialog](test-evidence/alumni-refined-modal.png).

Manual checks:

- [ ] Compare directory cards on desktop/tablet/mobile; ensure absent optional fields leave no placeholder rows and buttons align within each row.
- [ ] Open Further Details and confirm the outlined button, darker secondary text, smaller cover and Batch of YYYY wording.
- [ ] Switch all seven sections, including an empty section. Verify content-based panel height, one selected highlight and keyboard navigation.
- [ ] Scroll a long section and verify the sidebar remains accessible, including on a short viewport.
- [ ] Open the request popup on a laptop; verify Cancel and Send Request fit, the counter/validation work and smaller screens can scroll.
- [ ] Preview the enhancer on a copy of the existing database and review the recognized accounts and proposed fields.
- [ ] Apply twice; confirm the second run proposes no additional changes. Check that existing biography/company/skills/highlights and supplied links are preserved.
- [ ] Confirm passwords, account status, manually created accounts and mentorship history remain unchanged.

Files for this refinement: `static/network.css`, `templates/network_macros.html`, `templates/mentorship_modal.html`, new `demo_profiles.py`, new `enhance_demo_profiles.py`, new `tests/test_demo_enhancement.py`, README/profile-guide updates, this guide and its test/screenshot evidence. The admin portal, authentication, schema and mentorship backend are unchanged. No contact sharing, new request decision workflow, commit, push, merge or deployment is included.
