# AlumniConnect

### Alumni Network and Career Mentoring System

AlumniConnect is a web application developed as part of the Computational Thinking and Problem Solving with Python course. It helps students connect with alumni for career guidance, skill development and mentoring.

**Live website:** [AlumniConnect](https://alumni-mentor-python.onrender.com)

## 1. Features

- Student and alumni registration, login and logout.
- Alumni profiles with industry, expertise, job role and graduation year.
- Alumni directory with search and filters.
- Mentor suggestions based on student interests and alumni expertise.
- Mentorship requests with pending, accepted and rejected statuses.
- Participation reports and consent-based profile visibility.
- Password hashing, input validation and role-based access.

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

The SQLite database contains three main tables: `users`, `alumni_profiles` and `mentorship_requests`. The database file is created locally and is not tracked by Git.

## 5. Running the Project Locally

Install Python 3.12 and Git. Run the following commands in Windows PowerShell:

```powershell
git clone https://github.com/Kavin17-java/Alumni-Mentor_python.git
cd Alumni-Mentor_python
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe seed_expanded.py
.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser.

The expanded seed script creates 5 fictional students, 15 fictional alumni and 10 sample mentorship requests in a fresh database. One alumni profile is hidden from the public directory to demonstrate consent settings.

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

**Recorded final automated test result: 10 passed.**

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
- Start command: `python seed_expanded.py && gunicorn app:app`

The application uses SQLite. On free Render hosting, local database changes may be lost when the service restarts or redeploys. The seed script recreates fictional sample data when needed. This project is an educational prototype, not a production alumni service.
