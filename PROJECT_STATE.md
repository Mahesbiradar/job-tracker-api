# PROJECT_STATE.md

Last updated: 2026-12-21 after session S03

## Progress

- Sessions completed: S01, S02, S03
- Current session: S04
- Current milestone: M1 Foundation

## Environment

- Python version: 3.12.10
- Virtual environment: `.venv`
- Django version: 5.2.20
- Django REST Framework: Installed dependencies to be verified during later sessions.
- Database: SQLite development database currently present; PostgreSQL setup pending in S04.
- Repo URL: Not recorded
- Deployed URL: Not yet deployed

## What exists in the code

### Project structure

- `manage.py`: Django command-line entry point.
- `config/`: Main Django project configuration.
- `apps/accounts/`: Accounts application created.
- `apps/companies/`: Companies application created.
- `apps/applications/`: Applications application created.
- All three apps are registered in `INSTALLED_APPS`.
- AppConfig.name values use their full Python import paths.

### Configuration

- `config/settings.py`: Current Django settings.
- `config/urls.py`: Root URL configuration.
- `config/wsgi.py`: WSGI application entry point.
- `config/asgi.py`: ASGI application entry point.
- `config/views.py`: Contains the health-check view.

### Endpoints implemented

- GET `/api/v1/health/`
  - Returns `{"status": "ok"}`
  - Verified using Postman.
  - HTTP 200 OK.

### Models and business rules

- Models: None implemented yet.
- Custom user model: Pending S05.
- Business rules enforced: None yet.
- Migrations: No project-specific model migrations yet.

### Tests and CI

- Automated tests: Not implemented yet.
- CI: Not configured yet.
- Manual endpoint verification completed using Postman.

## Documentation

- `README.md`: Initial project skeleton created and committed.
- `docs/api-design.md`: REST API contract completed in S02.
- `docs/request-lifecycle.md`: Django request/response lifecycle documented in S03.
- Request lifecycle documentation includes middleware request and response processing, with response middleware executing in reverse order.
- S01 learning notes: Maintained separately, outside the repository.
- S02 learning notes: Maintained separately, outside the repository.
- S03 learning notes: Prepared during Phase 4, maintained separately, outside the repository.

## Decisions made

- API versioning: URL Path Versioning using `/api/v1/`.
- Pagination: Page-number for applications and companies; cursor for status history.
- Pagination limits: 20 default, 100 maximum.
- Throttling: Login 5/min, anonymous 20/min, authenticated 200/min.
- HATEOAS: Awareness only; no fully hypermedia-driven implementation.
- Django project package: `config`.
- Domain apps: `accounts`, `companies`, `applications`.
- Health endpoint implemented using plain Django `JsonResponse`.
- Django version aligned with the project specification: Django 5.2.20.
- PostgreSQL connection and split settings are deferred to S04.
- No migrations should be run before implementing the custom user model in S05.

## Git history

- S01 and S02 work committed previously.
- S03 commit:
  - Hash: `6b62e5b`
  - Message: `feat: initialize Django project and health endpoint`
  - Files changed: 32
  - Working tree verified clean after commit.
- S03 changes are committed locally.
- Local branch was one commit ahead of origin/main at the last verification.
- Push status: Not confirmed.

## Known issues / TODO

- Verify the PostgreSQL installation and configure the database in S04.
- Split settings into base, development and production configurations in S04.
- Configure environment variables and SECRET_KEY handling.
- Create `.env` and `.env.example`.
- Verify `.gitignore` protects environment secrets.
- Verify PostgreSQL connectivity using dbshell.
- Do not run migrations before S05 custom user model implementation.

## Weak topics from reviews

- Explain the Django request/response lifecycle in a precise technical sequence.
- Distinguish authentication from authorization.
- Distinguish middleware responsibilities from application business logic.
- Explain middleware request and response execution order.
- Distinguish a generally valid REST design from the exact project API contract.

## Next session

S04 — Settings, environment configuration, PostgreSQL.