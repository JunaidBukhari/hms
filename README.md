# Hospital Management System (HMS) Web App

A Django-based hospital management system prototype covering patient records, staff scheduling, billing and insurance workflows, and simulated patient monitoring.

## Overview

This repository is organized as a modular Django monolith with server-rendered templates, selective JavaScript enhancement, SQLite for local development, and an optional PostgreSQL-backed Docker deployment.

Current scope:
- Patient records management
- Staff scheduling and staffing requirements
- Billing and insurance claims
- Simulated patient monitoring
- Role-based access control for hospital staff

## Technology Stack

### Backend
- Python
- Django 5.1
- Django ORM
- Django auth, groups, and permissions

### Frontend
- Django templates
- Bootstrap 5
- Minimal JavaScript for progressive enhancement
- Shared template partials for reusable UI patterns

### Database
- SQLite by default for local development
- PostgreSQL via `DATABASE_URL` for containerized or production-style deployment

### Supporting Tools
- `pip` for dependency management
- `manage.py` for Django management commands
- Gunicorn for application serving in Docker or production-style environments
- Nginx reverse proxy configuration under `deploy/nginx/`

## Project Structure

- `hms_project/` Django project settings, URL routing, WSGI/ASGI entrypoints
- `core/` dashboard, permissions helper, and seed command
- `patients/` patient models, forms, views, admin, tests
- `scheduling/` staff, leave, staffing requirements, shifts, scheduling service
- `billing/` invoices, insurance claims, PDF export helper
- `monitoring/` vital readings, monitoring dashboard, simulation, JSON feed
- `templates/` shared layout, app pages, reusable partials
- `static/` project-level static assets
- `deploy/nginx/` Nginx configuration for Docker deployment
- `docker/` container entrypoint scripts

## How To Start The Project

### Run Locally

1. Create a virtual environment:

```powershell
py -m venv venv
```

2. Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Apply migrations:

```powershell
python manage.py migrate
```

5. Seed demo data:

```powershell
python manage.py seed_simulated_data
```

6. Start the development server:

```powershell
python manage.py runserver
```

7. Open the app:

```text
http://127.0.0.1:8000/
```

### Default Demo Users

- `admin` / `admin12345`
- `doctor_demo` / `doctor12345`
- `nurse_demo` / `nurse12345`
- `billing_demo` / `billing12345`

### Run With Docker

1. Copy the environment file:

```powershell
Copy-Item .env.example .env
```

2. Update the values in `.env` as needed, especially:
- `DJANGO_SECRET_KEY`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL`

3. Start the full stack:

```powershell
docker compose up --build
```

4. Open the app through Nginx:

```text
http://localhost/
```

The Docker stack includes:
- `web` running Django via Gunicorn
- `db` running PostgreSQL 16
- `nginx` serving as the reverse proxy and static file front end

Useful Docker commands:

```powershell
docker compose up --build -d
docker compose logs -f web
docker compose exec web python manage.py createsuperuser
docker compose down
```

## Application Modules

### Patients

The patient domain stores and manages:
- MRN and patient identifiers
- demographics and contact details
- admission status and dates
- assigned doctor
- department, ward, and bed
- diagnosis, medical history, treatment history, and prescriptions
- insurance details and emergency contact information

### Scheduling

The scheduling domain manages:
- staff members and departments
- qualifications and availability
- leave records
- staffing requirements by role, department, and shift
- generated and manual shift assignments

The scheduling service applies deterministic assignment rules that prioritize staffing requirements, availability, leave status, and weekly shift limits.

### Billing

The billing domain manages:
- invoices
- fee breakdowns and totals
- invoice statuses
- insurance claims linked to invoices
- PDF invoice export

### Monitoring

The monitoring domain manages:
- heart rate
- systolic and diastolic blood pressure
- oxygen saturation
- temperature
- alert status
- reading source and timestamp

The monitoring dashboard supports simulated readings, manual entry, patient-specific history, and a JSON feed for near-real-time polling.

## Roles And Access

The application uses Django authentication with group-based access patterns.

Primary roles:
- `Admin` for broad system access
- `Doctor` for patient and monitoring workflows
- `Nurse` for patient visibility and monitoring workflows
- `Billing` for invoice and insurance claim workflows

Views are protected through:
- `login_required`
- `permission_required`
- custom workflow-level group checks

## Configuration

Environment variables used by the project:
- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL`

If `DATABASE_URL` is not set, the app uses SQLite at `db.sqlite3`.

When `DJANGO_DEBUG=False`, the settings enable production-oriented security behavior such as secure cookies and proxy SSL handling.

## Deployment Notes

### SQLite vs PostgreSQL

SQLite is acceptable for:
- local development
- demos and prototypes
- single-server, low-concurrency usage

PostgreSQL is the better fit for:
- containerized deployment
- concurrent operational workflows
- stronger backup and production practices

### Production Shape

A practical production-style setup for this project is:
- Nginx
- Gunicorn
- Django application service or container
- PostgreSQL
- persistent storage for database and static assets

## Testing

The project includes Django test modules in each main app.

Run tests with:

```powershell
python manage.py test
```

Coverage should focus on:
- model behavior
- protected view behavior
- scheduling rules
- billing and claims workflows
- monitoring alert logic and feed responses

## Development Guidelines

- Prefer shared template partials over repeated page markup
- Keep business logic in models and services, not templates
- Keep permissions explicit at the view layer
- Add tests when introducing new workflow rules
- Keep the stack Django-native unless there is a clear need for added frontend complexity
