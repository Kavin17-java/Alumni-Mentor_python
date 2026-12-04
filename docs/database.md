# Database Contribution

**Team Member:** Kathyayini Ravikumar

**Branch:** feature/database

## Tools Used

Python, SQLite, SQL, pytest and GitHub.

## Files Developed

- db.py
- schema.sql
- seed.py
- tests/test_db.py
- docs/database.md

## Work Completed

- Created users, alumni profiles and mentorship request tables.
- Implemented data storage and retrieval.
- Alumni search and filtering.
- Consent-based alumni profiles in the original implementation. The current web application uses admin-controlled account activation; consent remains only in the legacy store/seed interface.
- Keyword-based mentor matching.
- Mentorship request tracking.
- Participation reports.
- Input validation and exception handling.

## Testing

The original database contribution recorded three passing database tests. That historical result is in [database-results.txt](test-evidence/database-results.txt). Current full-suite results, migration/privacy regression coverage and manual status are in [Testing and verification](testing.md).
