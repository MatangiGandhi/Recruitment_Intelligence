# Recruitment Intelligence + Business Analytics Platform

Built for the MBA Business Analytics SIP:
**"A Study on Recruitment Process Optimization Through Intelligent Workflow Automation: A Case Study of ZesTechinc"**

A working internal recruitment management platform — candidate intake through
placement and financial tracking — plus a modular AI-agent workflow layer,
Power BI-ready SQL views, and Google Forms/Drive integration points, built
around the real 55-row recruitment dataset supplied for this project.

---

## 1. What's actually running vs. what's structurally ready

Being upfront about this, because it matters for how you describe it in your
report:

| Layer | Status |
|---|---|
| Django app, database, CRUD, RBAC, dashboards, reports | **Fully working**, tested end-to-end against your real data |
| AI Agents (8) | **Fully working deterministic/rule-based demo logic** — not a trained ML model. See `agents/README.md`. Swappable for a real model/API later without touching the rest of the app. |
| Excel → Database seed import | **Fully working**, idempotent, tested against `Website_data.xlsx` |
| Microsoft SQL Server | **Structurally ready** (`DB_ENGINE=mssql` in `.env`) — built and documented for it, but developed/tested here against SQLite since no SQL Server instance was available in the build environment. See §5. |
| Power BI | **SQL views provided** (`database/powerbi_views.sql`) with a connection guide — Power BI Desktop itself isn't something this project runs for you. See §7. |
| Google Forms / Drive | **Mock service by default**, real integration point coded and documented (`services/google_forms_service.py`, `services/google_drive_service.py`) but not connected to live credentials. See §8. |

---

## 2. Project structure

```
zestech_platform/
├── manage.py
├── requirements.txt
├── .env.example
├── config/                  # Django settings, root urls, wsgi/asgi
├── apps/
│   ├── accounts/            # Custom User model, login/profile/settings, RBAC
│   ├── core/                 # Base template plumbing, nav, RBAC mixins, middleware
│   ├── candidates/           # Candidate Management (+ Excel import command)
│   ├── freelancers/          # Freelancer HR Management
│   ├── clients/               # Client Company Management
│   ├── jobs/                  # Job / Role Management
│   ├── workflow/              # Interview + Follow-up Management
│   ├── placements/            # Placement & Financial Tracking
│   ├── analytics/             # Executive Dashboard, Recruitment Analytics, Reports
│   ├── agents/                 # AI Agent Command Center (Django app: logs, approve/reject)
│   ├── integrations/           # Google Forms/Drive status page
│   ├── notifications/          # In-app notifications
│   └── activitylog/            # Audit log
├── agents/                    # The actual AI agent classes (deterministic demo logic)
├── services/                   # Excel import, Google Forms/Drive service layer
├── templates/                  # All HTML templates (Bootstrap 5 + Inter font)
├── static/                      # CSS/JS
├── media/                        # Uploaded resumes (created at runtime)
├── database/
│   ├── seed_data/Website_data.xlsx   # Your supplied dataset
│   └── powerbi_views.sql             # Power BI-ready SQL views
├── fixtures/                    # (reserved — the Excel import command is the seed mechanism)
└── tests/                       # Full test suite (models, auth, permissions, CRUD, import, agents, integrations)
```

---

## 3. Quick start (Windows + VS Code, SQLite — zero extra setup)

This gets you a running app in a few minutes with **no SQL Server needed** —
good for development and for demoing the platform.

```powershell
# 1. Extract the ZIP and open the folder in VS Code
#    File > Open Folder... > select the extracted "zestech_platform" folder

# 2. Open a terminal in VS Code (Terminal > New Terminal) and create a virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.example .env
#    (defaults are already fine for SQLite — no editing required to get started)

# 5. Run migrations (creates database/db.sqlite3)
python manage.py migrate

# 6. Import the supplied Excel dataset
python manage.py import_excel_data

# 7. Create an admin/superuser account
python manage.py createsuperuser

# 8. Start the server
python manage.py runserver

# 9. Open the site
#    http://127.0.0.1:8000/   -> log in with the superuser you just created
#    http://127.0.0.1:8000/admin/  -> Django admin
```

Re-running `python manage.py import_excel_data` is safe — it updates existing
records (matched by the original Excel row number) instead of duplicating them.

---

## 4. Roles — who to log in as

The Django admin (`/admin/`) is the fastest way to create additional
Freelancer HR / Recruiter login accounts and set their `role`:

- **ADMIN** — full access to every page, including Activity Logs, Google
  integration status, and can delete records.
- **RECRUITER** — candidate/workflow/placement/financial management,
  analytics, reports, AI Agent Command Center. Cannot delete or view
  Activity Logs.
- **FREELANCER** — sees only candidates assigned to them (link a
  `FreelancerHR` record to their user account via `/admin/`, field
  "User"). Can update CV status and contact details on their own
  candidates, and log follow-ups.

---

## 5. Switching to Microsoft SQL Server

1. Install SQL Server (Developer/Express edition is fine) and
   **"ODBC Driver 17 (or 18) for SQL Server"** from Microsoft — required on
   Windows for `pyodbc` to connect.
2. Create an empty database, e.g. `zestech_recruitment`.
3. In `.env`, set:
   ```
   DB_ENGINE=mssql
   DB_NAME=zestech_recruitment
   DB_USER=<your sql login>
   DB_PASSWORD=<your password>
   DB_HOST=localhost
   DB_PORT=1433
   DB_ODBC_DRIVER=ODBC Driver 17 for SQL Server
   ```
4. Install the MSSQL packages (already listed in `requirements.txt`):
   ```powershell
   pip install mssql-django pyodbc
   ```
5. Re-run:
   ```powershell
   python manage.py migrate
   python manage.py import_excel_data
   python manage.py createsuperuser
   ```

> This project was developed and tested against SQLite in the build
> environment (no SQL Server instance was available there). The Django
> ORM code is database-agnostic and the settings/config above follow the
> standard `mssql-django` setup, but you should run through migrate +
> import + a smoke test on your own SQL Server instance before treating
> it as verified end-to-end.

---

## 6. Excel import details

Command: `python manage.py import_excel_data [--file path\to\file.xlsx]`

- Defaults to `database/seed_data/Website_data.xlsx`.
- Reads the `Recruitment Data` sheet; validates all 12 required columns
  are present before importing anything.
- Creates/reuses `FreelancerHR`, `ClientCompany`, `JobRole` by name.
- Creates or updates `Candidate` + `Placement` + `FinancialTransaction`
  per row, matched on the original Excel **Sr No** — safe to re-run.
- Row-level errors are collected and reported without stopping the
  whole import (see the command's console output).
- Implementation: `services/excel_import_service.py`.

---

## 7. Power BI

1. Run `database/powerbi_views.sql` against your SQL Server database
   (SQL Server Management Studio, Azure Data Studio, or `sqlcmd`) — creates
   8 views including `vw_RecruitmentFunnel` (the main fact view), plus
   CV status, placement, role, freelancer, client, and financial summaries.
2. In Power BI Desktop: **Get Data → SQL Server** → your server/database →
   **Import** mode → select the `vw_*` views (not the raw Django tables).
3. Suggested measures (DAX) are listed at the bottom of the SQL file.

---

## 8. Google Forms / Drive integration

Runs in **mock mode** by default (`GOOGLE_INTEGRATION_MODE=mock` in `.env`)
— a small deterministic demo intake queue stands in for real Google Forms
submissions, so the platform is fully runnable and demoable with zero
Google setup. See it at `/integrations/`.

To connect real Google Forms/Drive:
1. Create a Google Cloud service account with access to the target Form
   and Drive folder.
2. Set `GOOGLE_SERVICE_ACCOUNT_FILE`, `GOOGLE_FORM_ID`,
   `GOOGLE_DRIVE_FOLDER_ID`, and `GOOGLE_INTEGRATION_MODE=live` in `.env`.
3. `pip install google-api-python-client google-auth google-auth-httplib2`
   (listed commented-out in `requirements.txt`).
4. Implement the two `NotImplementedError` methods in
   `services/google_forms_service.py` and `services/google_drive_service.py`
   — the interface, settings, and calling code (Resume Collection Agent)
   are already wired up to call whichever mode is active.

---

## 9. AI Agent layer

See `agents/README.md` for the full architecture and the
INPUT → PROCESSING → OUTPUT → DATABASE UPDATE → HUMAN APPROVAL contract
each of the 8 agents follows. Run them from **AI Agent Command Center**
(`/agents/`, Admin/Recruiter only). Suggestions that touch client/freelancer
assignment or create interview slots sit as "Pending Human Approval" until
approved from that screen.

---

## 10. Running tests

```powershell
python manage.py test
```

46 tests covering: model validation & signals, authentication, RBAC/permission
boundaries, candidate CRUD, Excel import (against the real seed file,
including idempotency and financial-total consistency), all 8 AI agents
(including the approval flow), and the Google integration mock service.

---

## 11. Troubleshooting

- **`ModuleNotFoundError: No module named 'apps'`** — make sure you're
  running commands from the project root (the folder containing
  `manage.py`), with the virtual environment activated.
- **`django.db.utils.OperationalError` on SQL Server** — double-check
  `ODBC Driver 17/18 for SQL Server` is installed, and that
  `DB_HOST`/`DB_PORT`/`DB_USER`/`DB_PASSWORD` in `.env` are correct.
- **Static files (CSS) not loading in production** — run
  `python manage.py collectstatic` and serve `staticfiles/` via your web
  server, or rely on `whitenoise` (already in `requirements.txt`) by adding
  it to `MIDDLEWARE` in `config/settings.py` if you deploy this beyond
  local development.
- **Forgot Password emails** — in dev mode (`EMAIL_BACKEND` console
  backend, the default), reset emails print to the terminal instead of
  actually sending — copy the reset link from there.
- **Re-importing Excel data** — safe to run repeatedly; it updates rather
  than duplicates.

---

## 12. Known limitations (be upfront about these in your report)

- AI agents are deterministic/rule-based demo logic, not trained models —
  clearly labeled throughout the code and UI.
- Interview/Follow-up data has no history in the source Excel file — those
  modules are fully functional but start empty until you use them.
- Google integration runs in mock mode until live credentials are supplied.
- MSSQL configuration is standard and complete, but wasn't tested against
  a live SQL Server instance in the build environment — test it against
  yours before relying on it for a live demo.

---

## 13. Project Description
Candidate Intake
↓
Resume Collection
↓
Resume Parsing
↓
Candidate Matching
↓
Freelancer Management
↓
Interview Coordination
↓
Follow-up
↓
Placement
↓
Financial Tracking
↓
Recruitment Analytics

---

## 14. Key modules

Document:
Candidate Management
Freelancer HR Management
Client Company Management
Job Role Management
Resume Collection
Resume Parsing
Candidate Matching
Interview Coordination
Follow-up Management
Placement & Financial Management
Recruitment Analytics
Reporting
Google Forms Integration
Google Drive Integration
Notification Management
AI Agent Command Center

---

## 15. Technology Stack
Backend       → Django
Language      → Python
Database      → SQL/SQLite development database
Frontend      → HTML, CSS, JavaScript
Integration   → Google Forms
File Storage  → Google Drive
Analytics     → Django Analytics Dashboard
Testing       → Django Test Framework
Version Ctrl  → Git/GitHub

---

## 16.  Installation and Setup

### 16.1 Clone the repository

```bash
git clone https://github.com/MatangiGandhi/Recruitment_Intelligence.git
cd Recruitment_Intelligence

```windows
python -m venv venv
venv\Scripts\activate

```Install dependencies
pip install -r requirements.txt

```Configure environment variables
    Create a .env file in the project root.
    Use .env.example as the reference:
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True

```Apply database migrations
python manage.py migrate

``` Run the test suite
python manage.py test
    Expected result:
    Ran 46 tests
    OK

```Start the development server
python manage.py runserver
Open the application at: http://127.0.0.1:8000/
