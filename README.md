# AlumniConnect

Version 1.1.0 adds purpose-based mentorship requests, private mentor contact sharing, acceptance and decline dialogs, status dashboards and consistent role navigation. See the [mentorship enhancement guide](docs/mentorship-enhancements.md) for migration, testing, complete file inventory and manual checks.

Demo-data disclaimer: demonstration alumni identities, employers, career histories, qualifications and achievements are synthetic and provided for academic demonstration. They do not represent verified individuals or employment records. Reserved example.com links are placeholders.

### Alumni Network and Career Mentoring System

AlumniConnect is a web application developed as part of the Computational Thinking and Problem Solving with Python course. It helps students connect with alumni for career guidance, skill development and mentoring.

**Live website:** [AlumniConnect](https://alumni-mentor-python.onrender.com)

## 1. Features

- Student registration and shared Student, Alumni and Admin login/logout.
- Admin-created alumni accounts, account activation and secure password resets.
- Alumni professional profiles with seven independently editable sections.
- Professional alumni directory with rich cards, eight search filters and keyword mentor suggestions.
- Dedicated alumni pages with a professional header and seven accessible profile sections.
- Mentorship request dialog with validation, character count and existing request status.
- Mentor suggestions based on student interests and alumni expertise.
- Mentorship requests with pending, accepted and rejected statuses.
- Admin overview, mentorship monitoring, Chart.js analytics and aggregate CSV export.
- Admin-controlled directory visibility through account activation.
- Password hashing, input validation and role-based access.

Admin Management setup, migration commands, full file inventory, test evidence, manual checks and Render configuration: [admin guide](docs/admin-management.md).

Feature 2: Detailed Alumni Profiles and Directory Enhancements ? setup, full file inventory, tests, screenshots and manual checklist: [profile guide](docs/alumni-profiles.md). No new migration is required.

Existing fictional seed profiles can be enhanced without replacing nonempty information: preview with `.venv\Scripts\python.exe enhance_demo_profiles.py`, then apply with `.venv\Scripts\python.exe enhance_demo_profiles.py --apply`. See the [compact layout and safe enhancement guide](docs/demo-profile-enhancement.md) for recognition rules and verification.

To refresh wording in previously generated demo profiles, preview with `.venv\Scripts\python.exe enhance_demo_profiles.py --refresh-generated`, then apply with `.venv\Scripts\python.exe enhance_demo_profiles.py --refresh-generated --apply`. Add `--database "path/to/alumni.db"` to select an existing database. Only exact matches to older generated fields on recognized seed accounts are replaced; edited fields, other accounts, passwords and mentorship history are preserved.

## 2. Team Contributions

| Team member | GitHub username | Branch | Responsibility |
| --- | --- | --- | --- |
| Kathyayini Ravikumar | `kathyayini2101-pro` | `feature/database` | SQLite database, schema, sample data and database testing |
| Karthikeyini | `kar20thiv-creator` | `feature/frontend` | HTML templates, CSS, user interface and frontend testing |
| Kavin R | `Kavin17-java` | `feature/backend` | Flask routes, authentication, validation, mentorship workflow and backend testing |

All three members contributed to the project through individual branches, commits, pull requests, peer reviews and testing.

Detailed contributions: [Database](docs/database.md), [Frontend](docs/frontend.md), [Backend](docs/backend.md).

## 3. Technologies Used

| Technology | Purpose |
| --- | --- |
| Python and Flask | Application logic and backend |
| SQLite | Database management |
| HTML, CSS and Jinja | Frontend |
| Git and GitHub | Version control and collaboration |
| pytest | Automated testing |
| GitHub Actions | Continuous integration |
| Render and Gunicorn | Web application hosting |
| Visual Studio Code | Development environment |

## 4. Project Structure

```text
Alumni-Mentor_python/
├── app.py
├── routes.py
├── db.py
├── schema.sql
├── seed.py
├── seed_expanded.py
├── requirements.txt
├── templates/
├── static/
├── tests/
├── docs/
├── .github/workflows/tests.yml
└── README.md
```

The SQLite database retains three main tables with expanded account and professional profile fields: `users`, `alumni_profiles` and `mentorship_requests`. The database file is created locally and is not tracked by Git.

## 5. Running the Project Locally

Install Python 3.12 and Git. Run the following commands in Windows PowerShell:

```powershell
git clone https://github.com/Kavin17-java/Alumni-Mentor_python.git
cd Alumni-Mentor_python
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m flask --app app init-db
.venv\Scripts\python.exe -m flask --app app create-admin --email admin@example.com --name "Administrator"
.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser.

Administrator initialization prompts twice for a hidden password. Existing installations should back up their database before startup; see the migration guide. Optional `python seed_expanded.py` creates 5 fictional students, 15 fictional alumni and 10 sample requests in a fresh demo database. One alumnus is inactive to demonstrate admin-controlled visibility. Repeated seeding preserves existing records.

### Demo Accounts

| Role | Email | Demo password |
| --- | --- | --- |
| Student | `student@example.com` | `DemoPass123` |
| Alumni | `asha@example.com` | `DemoPass123` |
| Alumni | `ravi@example.com` | `DemoPass123` |

These credentials are for fictional demonstration accounts only. Do not use real personal information or passwords on the public demo.

## 6. Testing

Individual modules were tested using pytest before integration. Integration tests were added to check the interaction between the Flask backend and SQLite database.

| Test file | Purpose |
| --- | --- |
| `test_smoke.py` | Basic application response |
| `test_db.py` | Database operations |
| `test_routes.py` | Backend functionality and validation |
| `test_frontend.py` | Frontend rendering |
| `test_integration.py` | Combined backend and database functionality |
| `test_admin.py` | Admin permissions, profiles, activation, credentials, analytics, migrations and seed preservation |
| `test_alumni_profiles.py` | Directory, seven-section profiles, filters, privacy, safe links, permissions and requests |

**Feature 2 complete suite: 95 passed in 70.00 seconds.** [Full result](docs/test-evidence/alumni-profiles-results.txt). Desktop, tablet and mobile Chrome checks passed with no JavaScript errors.

**Admin Management automated test result: 47 passed.** Full output is in [admin-results.txt](docs/test-evidence/admin-results.txt). Browser checks covered desktop/mobile layouts and the interactive creation flow.

Run all tests using:

```powershell
.venv\Scripts\python.exe -m pytest -v
```

Test records are available in [docs/test-evidence](docs/test-evidence/). GitHub Actions runs pytest automatically on pushes and pull requests. Full manual verification of the deployed website remains part of the final demonstration preparation.

## 7. GitHub Collaboration and Version Control

The team developed the project using separate feature branches and integrated the modules in the following order:

1. Initial project setup.
2. SQLite database development and integration.
3. Flask backend development and integration.
4. Frontend development and complete application integration.
5. Expanded sample data, final automated testing and deployment.
6. Final documentation.

Git commands used include `git clone`, `git status`, `git switch`, `git add`, `git commit`, `git push`, `git pull`, `git fetch`, `git merge` and `git log`.

Pull requests, peer reviews and automated tests were used during feature integration. Commit history records the development milestones. Branch protection for final and future changes is intended to require a pull request, peer approval and passing CI checks.

## 8. Prompt Engineering

As part of the course requirements, prompt engineering was incorporated into the development process. Structured prompts with clear objectives, technical requirements and expected outputs were used to support project planning, implementation, debugging, test case generation and documentation.

The team refined prompts when needed and evaluated AI-assisted outputs through local execution, pytest, GitHub Actions and peer reviews. This approach helped develop effective prompting, problem-solving and responsible AI usage skills alongside collaborative software development.

## 9. Deployment

AlumniConnect is deployed on Render using the `main` branch, Python and Gunicorn.

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app --workers 1 --bind 0.0.0.0:$PORT`
- Set a stable `SECRET_KEY`, `SESSION_COOKIE_SECURE=true`, and `DATABASE_PATH` on a persistent disk. Initialize the administrator through the running service Shell. See the [Render configuration guide](docs/admin-management.md#render-configuration).

The application uses SQLite. On free Render hosting, local database changes may be lost when the service restarts or redeploys. Run the optional seed script only for a fictional demo; it cannot preserve records across ephemeral filesystem replacement. This project is an educational prototype, not a production alumni service.
