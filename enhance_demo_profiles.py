"""Opt-in enhancement of recognized synthetic seed alumni.

Preview: python enhance_demo_profiles.py
Apply:   python enhance_demo_profiles.py --apply
Refresh old generated wording: python enhance_demo_profiles.py --refresh-generated --apply
"""
import argparse
import json
import os
import sqlite3
from pathlib import Path
from werkzeug.security import check_password_hash
from demo_profiles import SEED_ALUMNI, professional_example

RELATIONAL_FIELDS = {'industry', 'expertise', 'job_role', 'graduation_year', 'company', 'department'}


def missing(value):
    # Zero is a valid experience value. Nonempty collections are left intact,
    # including partially filled entries, rather than merging into authored data.
    return value is None or (isinstance(value, str) and not value.strip()) or value == [] or value == {}


def recognized_seed(row, record):
    name, email, industry, _, _, year, historic_name = record
    allowed_names = {value for value in (name, historic_name) if value}
    if row['role'] != 'alumni' or row['email'].lower() != email or row['name'] not in allowed_names:
        return False
    if not missing(row['industry']) and row['industry'] != industry:
        return False
    if not missing(row['graduation_year']) and row['graduation_year'] != year:
        return False
    # This is the already-published fictional seed password, used only as a
    # conservative fingerprint. Never write credentials or change a real account.
    return check_password_hash(row['password_hash'], 'DemoPass123')


def enhance(path, apply=False, refresh_generated=False):
    """No account inserts, schema changes, status changes or mentorship writes."""
    path = Path(path).resolve()
    if not path.is_file():
        raise ValueError('Database not found. Select an existing database with --database or DATABASE_PATH.')
    mode = 'rw' if apply else 'ro'
    conn = sqlite3.connect(path.as_uri() + '?mode=' + mode, uri=True, timeout=30)
    conn.row_factory = sqlite3.Row
    changes = []
    skipped = []
    try:
        conn.execute('PRAGMA foreign_keys=ON')
        # Lock before reading on apply: a concurrent edit cannot become stale
        # between the missing-field check and the profile update.
        conn.execute('BEGIN IMMEDIATE' if apply else 'BEGIN')
        for record in SEED_ALUMNI:
            row = conn.execute('''SELECT u.name,u.email,u.password_hash,u.role,p.*
                FROM users u JOIN alumni_profiles p ON p.user_id=u.id WHERE u.email=? COLLATE NOCASE''', (record[1],)).fetchone()
            if row is None:
                continue
            if not recognized_seed(row, record):
                skipped.append(record[1])
                continue
            details = json.loads(row['details'])
            if not isinstance(details, dict):
                raise ValueError('Invalid profile details; no enhancements saved.')
            defaults = professional_example(record)
            previous = []
            if refresh_generated:
                from demo_profile_legacy import legacy_professional_example, legacy_expanded_profile
                previous = [legacy_professional_example(record), legacy_expanded_profile(record)]
            # Mirror authored expertise instead of inventing a conflicting skill list.
            if not missing(row['expertise']):
                defaults['skills'] = [skill.strip() for skill in row['expertise'].split(',') if skill.strip()]
            elif isinstance(details.get('skills'), list) and details['skills']:
                defaults['expertise'] = ', '.join(details['skills'])
            relational = {}
            filled = []
            for field, value in defaults.items():
                existing = row[field] if field in RELATIONAL_FIELDS else details.get(field)
                generated = refresh_generated and any(field in old and existing == old[field] for old in previous)
                if (not missing(existing) and not generated) or missing(value) or existing == value:
                    continue
                if field in RELATIONAL_FIELDS:
                    relational[field] = value
                else:
                    details[field] = value
                filled.append(field)
            if not filled:
                continue
            changes.append({'name': row['name'], 'fields': filled})
            if apply:
                assignments = [f'{field}=?' for field in relational]
                values = list(relational.values())
                if any(field not in RELATIONAL_FIELDS for field in filled):
                    assignments.append('details=?')
                    values.append(json.dumps(details, ensure_ascii=False))
                conn.execute('UPDATE alumni_profiles SET ' + ','.join(assignments) + ' WHERE user_id=?', values + [row['user_id']])
        if apply:
            conn.commit()
        else:
            conn.rollback()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return {'changes': changes, 'skipped': skipped}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', default=os.environ.get('DATABASE_PATH', str(Path(__file__).parent / 'instance' / 'alumni.db')),
                        help='Existing SQLite database (defaults to DATABASE_PATH or instance/alumni.db).')
    parser.add_argument('--apply', action='store_true', help='Fill missing demo fields. Without this flag, preview only.')
    parser.add_argument('--refresh-generated', action='store_true',
                        help='Also replace exact matches to older generated demo fields; preserve edited values.')
    args = parser.parse_args(argv)
    try:
        result = enhance(args.database, apply=args.apply, refresh_generated=args.refresh_generated)
    except (ValueError, sqlite3.Error, TypeError) as exc:
        parser.exit(1, f'Enhancement stopped: {exc}\n')
    action = 'Updated' if args.apply else 'Would update'
    for change in result['changes']:
        print(f"{action} {change['name']}: {', '.join(change['fields'])}")
    print(f"{action} {len(result['changes'])} recognized fictional alumni profiles.")
    if result['skipped']:
        print(f"Skipped {len(result['skipped'])} accounts that did not match the conservative seed fingerprint.")
    if not args.apply:
        print('Preview only; no records changed. Add --apply to save the listed fields.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
