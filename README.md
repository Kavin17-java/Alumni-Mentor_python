# AlumniConnect
### Alumni Network and Career Mentoring System

AlumniConnect is a web application that helps students connect with alumni for career guidance and mentoring. Students can discover alumni based on their professional background and interests, send mentorship requests and track their progress. Alumni can manage their profiles and respond to requests while controlling their visibility in the directory.

This project was developed by a team of three as part of the Computational Thinking and Problem Solving with Python course.

## 1. Problem statement and objectives

Students often find it difficult to identify alumni who can guide them in choosing a career, developing skills or understanding industry expectations. AlumniConnect provides a common platform to make these connections easier.

- Maintain alumni profiles with the user's consent.
- Help students find suitable mentors using search filters and interests.
- Allow students and alumni to manage mentorship requests.
- Provide a simple report of mentoring participation.
- Apply Python programming, database management, automated testing and collaborative development using GitHub.

## 2. Features

| Module | Functionality |
| --- | --- |
| User accounts | Student and alumni registration, login and logout |
| Alumni profiles | Manage industry, expertise, job role, graduation year and visibility |
| Alumni directory | Search by industry, expertise, job role and graduation year |
| Mentor suggestions | Match student interests with alumni expertise using keywords |
| Mentorship requests | Send requests and track pending, accepted or rejected status |
| Participation reports | Display visible alumni and mentorship request statistics |
| Privacy and validation | Consent-based directory, password hashing, role checks and form validation |

These are the features implemented across the individual project branches. Full end-to-end verification is pending integration.

## 3. Technologies used

| Technology | Purpose |
| --- | --- |
| Python | Application logic and database operations |
| Flask | Web application and backend routes |
| SQLite | Local relational database |
| HTML, CSS and Jinja | Web pages, styling and dynamic templates |
| pytest | Automated testing |
| Git and GitHub | Version control and team collaboration |
| GitHub Actions | Automated tests on pushes and pull requests |
| Visual Studio Code | Development environment |
| Render | Planned web application hosting |
| ChatGPT | AI-assisted planning, coding, testing and debugging |

## 4. Team contributions

| Team member | GitHub username | Branch | Responsibility |
| --- | --- | --- | --- |
| Kathyayini Ravikumar | `kathyayini2101-pro` | `feature/database` | SQLite schema, database operations, sample data and database tests |
| Frontend team member | `kar20thiv-creator` | `feature/frontend` | HTML templates, CSS, page layout and frontend tests |
| Kavin R | `Kavin17-java` | `feature/backend` | Flask routes, authentication, form validation, mentorship workflow and backend tests |

Detailed contributions: [Database](docs/database.md), [Backend](docs/backend.md), [Frontend](docs/frontend.md).

## 5. Project structure

The following is the intended structure after the feature branches are integrated:

```text
Alumni-Mentor_python/
├── .github/workflows/tests.yml
├── app.py                  # Flask application setup
├── routes.py               # Backend routes and validation
├── db.py                   # SQLite database operations
├── schema.sql              # Database table definitions
├── seed.py                 # Original sample accounts
├── requirements.txt        # Python dependencies
├── static/style.css        # Website styling
├── templates/              # HTML and Jinja templates
├── tests/                  # Individual and integration tests
├── docs/                   # Team contributions and test evidence
└── README.md               # Project documentation
```

The `instance/alumni.db` database is created locally and is excluded from version control. The expanded seed script and integration test file will be included in the structure once committed and merged.

## 6. Database design

| Table | Purpose |
| --- | --- |
| `users` | User ID, name, email, password hash and role |
| `alumni_profiles` | Alumni expertise, industry, job role, graduation year and consent |
| `mentorship_requests` | Student ID, alumni ID, request message, status and creation time |

Each alumni profile references a user account. Each mentorship request links a student to an alumni profile. Unique email addresses and student–alumni request pairs help prevent duplicate records. Passwords are stored as hashes, not plain text.

## 7. Installation and local setup

### Prerequisites

- Python 3.12 (the version used by GitHub Actions)
- Git
- A web browser

### Windows PowerShell

Clone the repository:

```powershell
git clone https://github.com/Kavin17-java/Alumni-Mentor_python.git
cd Alumni-Mentor_python
```

Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create the local database and insert the original fictional accounts:

```powershell
.venv\Scripts\python.exe seed.py
```

Start the application:

```powershell
.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in a browser. Press `Ctrl+C` in the terminal to stop the server.

Full functionality requires the final integrated version of `main`.

## 8. Demo accounts

The original `seed.py` script creates one student and three alumni accounts. The following credentials are intended for the demonstration:

| Role | Email | Demo password |
| --- | --- | --- |
| Student | `student@example.com` | `DemoPass123` |
| Alumni | `asha@example.com` | `DemoPass123` |
| Alumni | `ravi@example.com` | `DemoPass123` |
| Alumni (hidden from directory) | `private@example.com` | `DemoPass123` |

All accounts are fictional. The credentials must not be reused for real accounts. The private alumni profile demonstrates that alumni without consent are excluded from search results.

An expanded local dataset with 5 students, 15 alumni and 10 mentorship requests has been prepared. It will be added to the shared repository after integration. Until then, a fresh clone using the original seed script creates only four accounts.

## 9. Automated testing

The team uses pytest to check application functionality, valid and invalid inputs, database operations and access permissions.

Run the entire test suite:

```powershell
.venv\Scripts\python.exe -m pytest -v
```

| Test file | Coverage |
| --- | --- |
| `tests/test_smoke.py` | Basic application startup and page response |
| `tests/test_db.py` | Database logic, consent, requests and reports |
| `tests/test_routes.py` | Authentication and backend validation |
| `tests/test_frontend.py` | Frontend rendering |
| `tests/test_integration.py` | Planned combined backend and SQLite checks during integration |

### Test results and evidence

- Individual database, backend and frontend testing has been completed.
- Database merge into `main`: 4 tests passed after merging.
- Database and frontend individual test evidence has been recorded.
- Backend evidence, combined integration results and final test results: pending.

Test records are maintained in `docs/test-evidence/`. GitHub Actions also runs pytest automatically on pushes and pull requests using `.github/workflows/tests.yml`.

## 10. GitHub collaboration

Each member works on an individual feature branch. Changes are committed, pushed and submitted through a pull request for peer review and automated testing.

Git commands used in the collaboration workflow include:

| Command | Purpose |
| --- | --- |
| `git clone` | Copy the repository locally |
| `git switch` | Change branches |
| `git status` | Inspect working tree changes |
| `git add` | Stage selected changes |
| `git commit` | Record a set of changes |
| `git push` | Upload local commits |
| `git pull` | Obtain and integrate remote updates |
| `git fetch` | Retrieve remote updates without merging them into the current branch |
| `git merge` | Combine branch histories |
| `git log` | View commit history |

Integration is being carried out in the order database, backend and frontend, with combined tests before subsequent merges. Initial peer reviews are complete; new integration changes must be reviewed before merging. Protection for `main` is planned to require pull requests, peer approval and successful test checks. It has not yet been enabled and will apply to future merges only.

## 11. Prompt Engineering and AI-Assisted Development

Prompt engineering was incorporated into the project development process to improve planning, problem-solving, debugging and code quality. Structured prompts with clear objectives, technical requirements and expected outputs were used throughout different stages of development.

### Applications of Prompt Engineering

| Application | Purpose |
| --- | --- |
| Project Planning | Identifying system requirements, defining modules and distributing responsibilities among team members. |
| Code Development | Obtaining implementation suggestions based on the selected technologies and project requirements. |
| Error Analysis | Understanding error messages, identifying possible causes and finding suitable solutions. |
| Test Case Generation | Identifying valid inputs, invalid inputs, boundary conditions and expected results for pytest. |
| Code Review | Reviewing implementation logic, identifying potential issues and suggesting improvements. |
| Documentation | Organizing technical information, setup procedures and project documentation. |

### Verification and Responsible AI Usage

AI-generated suggestions were evaluated through practical implementation, local execution, automated testing and peer reviews. The team used pytest and GitHub Actions to verify functionality and identify errors before integration.

This approach helped the team understand the importance of writing effective prompts, evaluating generated responses and applying AI tools responsibly within a structured software development process.

## 12. Deployment and demonstration

**Hosting platform:** Render (planned)

**Live website:** Pending final integration, testing and deployment.

The planned Render build command is `pip install -r requirements.txt`. The application uses `gunicorn app:app` as its production server command. Demo database initialization and a secure `SECRET_KEY` environment variable must be configured for deployment.

### Demonstration workflow

1. Register or log in as a student.
2. Browse and filter alumni profiles.
3. Search for a suitable mentor and send a request.
4. Log in as the corresponding alumni account and accept or reject the request.
5. Log in as the student and verify the updated status.
6. View participation statistics and demonstrate consent-based visibility.

Screenshots of the working application and deployed website can be added after final verification.

## 13. Limitations and future improvements

- Mentor suggestions use simple keyword matching, not machine learning.
- Email verification, password recovery, real-time chat and notifications are not implemented.
- The current application is an educational prototype using fictional data, not a production alumni service.
- SQLite data on ephemeral hosting storage may be lost on restart or redeployment unless persistent storage is configured.
- Future versions could include institutional verification, improved matching, notifications and a production-ready database.

## 14. Current project status

- [x] Individual development and testing
- [x] Initial peer reviews
- [x] Database merge and post-merge testing
- [ ] Backend test evidence, integration and merge
- [ ] Frontend integration and merge
- [ ] Commit expanded sample data and verify demo accounts
- [ ] Final pytest and manual website verification
- [ ] Branch protection
- [ ] Render deployment and live website link
- [ ] Final README updates and demonstration screenshots

