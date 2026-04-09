# SkyTrace - HBA Automation Dashboard

A Django-based enterprise dashboard following the HPE design system.

## Quick Start

```bash
# 1. Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py migrate

# 4. Create superuser (for login)
python manage.py createsuperuser

# 5. Run the server
python manage.py runserver
```

Then visit: http://127.0.0.1:8000/

## Default URLs

- `/login/` - Login page
- `/dashboard/` - Main dashboard
- `/logs/` - Log files with table, sorting, pagination
- `/run-test/` - Multi-step test wizard
- `/change-password/` - Change password

## Project Structure

```
skytrace_project/
├── manage.py
├── requirements.txt
├── skytrace/           # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── dashboard/          # Main app
│   ├── models.py       # Config, Execution, LogFile models
│   ├── views.py        # All views with dummy data
│   ├── urls.py
│   └── admin.py
├── templates/          # HTML templates
│   ├── base.html
│   └── dashboard/
│       ├── login.html
│       ├── navbar.html
│       ├── dashboard.html
│       ├── logs.html
│       ├── run_test.html
│       └── change_password.html
└── static/
    ├── css/dashboard.css
    └── js/dashboard.js
```
