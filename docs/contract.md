# Shared contract

`app.py` creates the Flask app and injects a `SQLiteStore` into the existing routes and admin blueprint. Every POST requires a session CSRF token. Protected routes verify role, active status and session version from SQLite on each request. Password resets and activation changes revoke prior sessions.

## Public and member routes

- `/register` GET/POST: `name,email,password,role=student`; public alumni/admin registration is rejected.
- `/login` GET/POST: `email,password`. Destinations are `/directory`, `/profile` and `/admin/` for student, alumni and admin respectively.
- `/logout` POST.
- `/directory` GET: student only; `industry,expertise,job_role,graduation_year,interest`. Results and mentor suggestions include active alumni only.
- `/profile` GET/POST: alumni only, always the authenticated account. `section` selects one of `overview,education,work,skills,highlights,mentorship,links`. Forms contain the section's fields only. Role, account status, target ID and visibility consent are never accepted from these forms.
- `/requests/new` POST: students submit `alumni_id,message`; active participants required.
- `/requests` GET: a member's own requests.
- `/requests/<id>/status` POST: only the owning active alumnus may accept/reject a pending request.
- `/reports` GET: existing aggregate participation report.

## Admin routes

All routes under `/admin` use blueprint-level server authorization.

- `/admin/` GET: live overview.
- `/admin/alumni` GET: `q,company,industry,department,batch,status` filters.
- `/admin/alumni/add` GET/POST: five-step creation; identity and credentials required, professional fields optional.
- `/admin/alumni/<id>` GET: admin profile preview.
- `/admin/alumni/<id>/edit` GET/POST: one of the seven profile sections.
- `/admin/students` GET: `q,department,batch,status` filters.
- `/admin/users/<id>/status` POST: `active=0|1`; student/alumni accounts only.
- `/admin/users/<id>/password` GET/POST: `password,confirm_password`; student/alumni accounts only, secure replacement and session revocation.
- `/admin/requests` GET: read-only monitoring with `q,status` filters.
- `/admin/reports` GET and `/admin/reports/export.csv` GET: charts and aggregate-only export.
- `/admin/settings` GET/POST: administrator password change with `current_password,password,confirm_password`.

## Store and profiles

Existing methods remain available: `init_db`, `create_user`, `get_user`, `get_user_by_email`, `get_profile`, `search_alumni`, `suggest_mentors`, `create_request`, `list_requests`, `update_request_status`, `participation_report`. `save_profile(...,consent)` remains for the legacy seed/store interface only and maps its status to account activation. No web route exposes it.

New store methods: `create_alumni(data,password_hash)` atomically creates account/profile; `update_profile(id,data)` merges a validated section; `set_active(id,active)`; `reset_password(id,password_hash)`; `manage_users(role,filters)`; `monitor_requests(status,q)`; `admin_analytics()`.

`profiles.py` defines section fields, dynamic collection shapes, mentorship options and backend validation shared by admin creation and both profile editors. Searchable fields are relational. Optional structured profile collections are JSON text in `alumni_profiles.details`. `get_profile` merges them for rendering. Database schema/migration details and setup commands are in [admin-management.md](admin-management.md).

The current user template context exposes only `id,name,role`. Account lists and password reset templates never receive password hashes. All templates use Jinja autoescaping; browser previews construct text nodes rather than injecting profile HTML.
