# Fictional demo profiles and maintenance

The project uses synthetic professional examples for academic demonstration. Identities, employers, qualifications and achievements are not verified records; reserved `example.com` links are placeholders. No real LinkedIn/GitHub identities are invented by the generator. The [directory guide](alumni-profiles.md) describes the current compact cards, seven-section profiles and responsive navigation.

## Preview and apply missing information

The separate enhancement command is optional. Normal startup and seed reruns do not enrich existing profiles. From the project root, preview first:

```powershell
.venv\Scripts\python.exe enhance_demo_profiles.py --database "instance/alumni.db"
```

Review the recognized accounts and proposed fields, then apply if appropriate:

```powershell
.venv\Scripts\python.exe enhance_demo_profiles.py --database "instance/alumni.db" --apply
```

Without `--database`, the command uses `DATABASE_PATH` or the default `instance/alumni.db`. It requires an existing compatible database, does not run migrations and never creates missing accounts/profiles/databases. Back up the selected database before applying. The website reflects saved changes after refresh; Flask need not restart.

## Conservative recognition and preservation

Recognition requires a known seed email, exact canonical/historical seed name, an alumni account with a profile, matching original industry/batch when populated, and a hash matching the public fictional seed password. The password is checked, never changed or printed. This is a conservative fingerprint; it cannot prove origin if someone manually recreates an identical seed record.

Renamed accounts, changed passwords, other roles, unknown emails and conflicting industry/batch values are skipped. There is no force option. Use normal authorized profile editing for those accounts.

Only null values, whitespace-only text, empty lists and empty dictionaries are missing. Zero years of experience is valid. Nonempty collections are preserved as a whole, including partially completed entries. Existing expertise supplies a missing skills list; existing skills can supply missing expertise. Unknown JSON fields and supplied professional links remain intact.

The command does not change identity, passwords, activation, registration dates, sessions or mentorship requests. Default mode never replaces nonempty professional information. Preview is read-only. Apply locks before reading, uses a transaction and rolls back on failure. Repeating apply has no effect unless additional eligible fields become missing.

## Refresh earlier generated wording

New seeds and missing-field enhancement use the current descriptions in `demo_profiles.py`. To refresh exact older generated values, preview and then apply:

```powershell
.venv\Scripts\python.exe enhance_demo_profiles.py --database "instance/alumni.db" --refresh-generated
.venv\Scripts\python.exe enhance_demo_profiles.py --database "instance/alumni.db" --refresh-generated --apply
```

This mode requires the same account fingerprint. A nonempty field can change only if it exactly matches earlier enhancer/expanded-seed output retained in `demo_profile_legacy.py`. Edited text, custom employers, changed collections, unknown fields and supplied links remain intact; collections are compared as a whole. Account, credential, status and mentorship tables are not written. Refresh is never applied automatically.

## Testing and evidence

Current automated results and manual status are in [Testing and verification](testing.md). Existing tests cover read-only previews, missing databases, conservative recognition, nonempty/zero/collection preservation, expertise consistency, repeatability, rollback, both earlier generators and full account/mentorship-history preservation.

Historical logs: [compact/enhancement tests](test-evidence/alumni-refinement-results.txt), [wording-refresh tests](test-evidence/demo-wording-refinement-results.txt) and [saved browser checklist](test-evidence/demo-wording-refinement-browser-results.txt). The last checklist duplicates the mentorship browser record and is not independent evidence of a fresh browser run. Earlier measured card/dialog dimensions are historical observations rather than current acceptance results.

Historical screenshots: [directory](test-evidence/alumni-refined-directory.png), [profile](test-evidence/alumni-refined-profile.png), [mobile profile](test-evidence/alumni-refined-mobile.png), [request dialog](test-evidence/alumni-refined-modal.png). Before a demonstration, check preview/apply on a disposable copy, repeat apply, and confirm authored fields, accounts and mentorship history remain intact. No working database was enhanced during this documentation review.
