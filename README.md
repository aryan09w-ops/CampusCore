# CampusCore

A student management system built with Django. Administrators manage student records and courses. Students sign in to see their own profile.

![Dashboard](screenshots/admin_dashboard.png)

## Features

**Administrators**

- Dashboard with enrolment totals, students per course and recent additions
- Student directory with search, course and status filters, and pagination
- Add a student and their login account in one step
- Course management, with protection against deleting a course that has students

**Students**

- View their own profile and academic details
- Change their password

**Under the hood**

- Staff-only pages return 403 to students and send anonymous visitors to sign in
- Deactivating a student blocks sign-in and ends any open session on its next request
- Accounts created in the app go through Django's password validators
- Configuration comes from environment variables, with secure cookies and HTTPS redirects when `DEBUG` is off
- Automated tests cover permissions, sign-in, record management, filters and data migrations

## Getting started

Requires Python 3.12 or newer. The commands below are for Windows PowerShell. On macOS or Linux, activate with `source .venv/bin/activate` and use `cp` instead of `Copy-Item`.

```powershell
git clone https://github.com/aryan09w-ops/CampusCore.git
cd CampusCore
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `SECRET_KEY` in `.env` (the file shows how to generate one), then:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/, sign in as an administrator, and add a course before adding students.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | none, required | Django's signing key |
| `DEBUG` | `False` | Set to `True` for local development only |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated host names |
| `CSRF_TRUSTED_ORIGINS` | empty | Comma-separated origins, such as `https://campus.example.com` |
| `SQLITE_PATH` | `db.sqlite3` | Database file location |
| `SECURE_SSL_REDIRECT` | on when `DEBUG` is off | Redirect HTTP to HTTPS |
| `TRUST_PROXY_SSL_HEADER` | `False` | Trust `X-Forwarded-Proto` from a proxy that always sets it |

In production, run `python manage.py collectstatic` and have your web server serve `staticfiles/` at `/static/`.

## Commands

| Command | Purpose |
| --- | --- |
| `python manage.py test` | Run the test suite |
| `python manage.py create_student_accounts` | Create logins for students that have none |

`create_student_accounts` writes temporary passwords to a CSV file in plain text. Hand them out, then delete the file.

## Project structure

```text
student_management/     Settings and root URLs
students/
    models.py           Course and Student
    services.py         Operations that keep students and login accounts in step
    forms.py            Sign-in, record and filter forms
    mixins.py           Access control for views
    views.py, urls.py   Pages and routes
    management/         create_student_accounts command
    templates/, static/ Interface
    tests/              Test suite
```

## Screenshots

| Student directory | Add student |
| --- | --- |
| ![Student directory](screenshots/student_directory.png) | ![Add student](screenshots/add_students.png) |

![Student profile](screenshots/student_profile.png)
