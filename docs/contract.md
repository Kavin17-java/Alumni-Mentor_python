# Shared route and data contract

This reference describes current application behavior. See the [README](../README.md) for setup, [feature guides](../README.md#project-files-and-further-documentation) for user workflows, and [Testing and verification](testing.md) for evidence.

`app.py` creates Flask and injects `SQLiteStore` into member routes and the admin blueprint. Normal POST requests require a session CSRF token. Protected routes check the account's role, activation and session version. Password resets and activation changes revoke prior sessions. Templates receive only `id`, `name` and `role` in the current-user context, not password hashes.

## Public and member routes

| Route | Access and behavior |
| --- | --- |
| `/`, `/register`, `/login` | Public home; registration accepts students only. Login redirects students to `/directory`, alumni to `/profile`, admins to `/admin/`. |
| `/logout` POST | Clears the session. |
| `/directory` GET | Signed-in active members; filters: `name`, `industry`, `expertise`, `company`, `job_role`, `department`, `graduation_year`, `interest`. Active alumni only. |
| `/alumni/<id>` GET | Professional profile; `section` selects one of seven panels. Inactive alumni are visible only to admins. Edit links appear for the owner/admin. |
| `/profile` GET/POST | Alumni only, always the authenticated account. `section` is `overview`, `education`, `work`, `skills`, `highlights`, `mentorship` or `links`. Role, activation, target ID and visibility consent cannot be changed through these forms. |
| `/requests/new` POST | Students submit `alumni_id`, required valid `purpose` and a 1-500 character `message`. Both participants must be active; duplicates are blocked. |
| `/requests` GET | Participants' own requests; admins redirect to monitoring. Accepted shared details are participant-only; contact action buttons are student-only. Response uses `Cache-Control: no-store`. |
| `/requests/<id>/status` POST | Receiving active alumnus only. Accept/decline a pending request once, or use `add_contacts=1` once for an accepted request lacking contacts. |
| `/reports` GET | Signed-in active members; existing aggregate participation report. |

Request creation normally redirects to `/requests`. With `X-Requested-With: XMLHttpRequest`, success is HTTP 201 JSON containing `message`, `status`, `alumni_id`, `requests_url`; validation failure is HTTP 400 JSON. The header grants no extra permission and both paths use the same validation/CSRF rules.

Responses submit `status`, selected `methods` and the corresponding `shared_email`, `shared_whatsapp`, `shared_linkedin`, with optional `acceptance_message`. Declines use optional `rejection_reason` and `rejection_message`. The server validates the selected fields and expected current status. Pending/rejected view data excludes contacts; monitoring and exports exclude private response data. See the [mentorship guide](mentorship-enhancements.md).

## Admin routes

All `/admin` routes use blueprint-level server authorization for an active admin session.

| Route | Behavior |
| --- | --- |
| `/admin/` GET | Community counts, recent alumni and activity. |
| `/admin/alumni` GET | Filters: `q`, `company`, `industry`, `department`, `batch`, `status`. |
| `/admin/alumni/add` GET/POST | Five-step account/profile creation; name, email and matching valid passwords required. |
| `/admin/alumni/<id>` GET | Admin profile preview, including inactive alumni. |
| `/admin/alumni/<id>/edit` GET/POST | Edit one of the seven profile sections. |
| `/admin/students` GET | Filters: `q`, `department`, `batch`, `status`. |
| `/admin/users/<id>/status` POST | Activate/deactivate student/alumni with `active=0` or `1`; preserve history. |
| `/admin/users/<id>/password` GET/POST | Replace student/alumni password using matching `password`, `confirm_password`; revoke sessions. |
| `/admin/requests` GET | Read-only monitoring, filtered by `q` and `status`; no private shared contacts or response messages. |
| `/admin/reports`, `/admin/reports/export.csv` GET | Analytics and aggregate-only CSV. |
| `/admin/settings` GET/POST | Admin password change using `current_password`, `password`, `confirm_password`. |

## Storage and validation

`SQLiteStore` provides account/profile creation and retrieval, search/suggestions, request creation/responses, account activation, password resets, monitoring and analytics. `create_alumni` creates account/profile atomically; `update_profile` merges a validated section. Account/searchable fields are relational; optional collections use JSON text in `alumni_profiles.details`. Relational values take precedence when reading profiles.

`save_profile(..., consent)` remains for legacy seed/store compatibility and maps consent to account activation. Current web forms do not expose it; admins control visibility. `create_request` defaults the purpose to Other for older scripts, while the web form requires an explicit purpose. Schema version 3 and repeatable migration are described in [admin operations](admin-management.md#database-backup-and-migration).

`profiles.py` defines section fields, collections and validation. `public_profile` allows professional fields only, excludes login/private data and sanitizes URLs when reading. `mentorship.py` validates purposes, contact methods and response fields. SQL uses parameters, passwords are hashed, Jinja autoescapes text, and browser previews use text nodes. Password hashes are never supplied to account-list or reset templates.
