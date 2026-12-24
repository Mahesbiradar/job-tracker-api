# PROJECT_STATE.md

Last updated: 2026-12-23 after session S04

## Progress

- Sessions completed: S01, S02, S03, S04
- Current session: S05
- Current milestone: M1 Foundation

## Environment

- Python version: 3.12.10
- Virtual environment: `.venv`
- Django version: 5.2.20
- Django REST Framework: Installed dependencies; further verification pending.
- Database: PostgreSQL configured and connectivity verified through Django shell.
- PostgreSQL database: `job_tracker_db`
- PostgreSQL user: `postgres`
- PostgreSQL native CLI (`psql`): Not installed on Windows; `dbshell` not verified.
- Repo URL: Not recorded
- Deployed URL: Not yet deployed

## What exists in the code

### Project structure

- `manage.py`: Django command-line entry point.
- `config/`: Main Django project configuration.
- `config/settings/`: Split settings package.
  - `__init__.py`
  - `base.py`
  - `dev.py`
  - `prod.py`
- `apps/accounts/`: Accounts application created.
- `apps/companies/`: Companies application created.
- `apps/applications/`: Applications application created.
- All three apps are registered in `INSTALLED_APPS`.
- AppConfig.name values use their full Python import paths.

### Configuration

- Shared settings are maintained in `config/settings/base.py`.
- Development settings are maintained in `config/settings/dev.py`.
- Production settings are maintained in `config/settings/prod.py`.
- `manage.py` defaults to `config.settings.dev`.
- `config/wsgi.py` defaults to `config.settings.prod`.
- `config/asgi.py` defaults to `config.settings.prod`.
- `python-decouple` is used for environment configuration.
- `SECRET_KEY` is read from environment configuration.
- Production `DEBUG` is set to False.
- Production `ALLOWED_HOSTS` is parsed using `Csv()`.
- PostgreSQL connection settings are read from environment configuration.
- `.env` contains local configuration and is ignored by Git.
- `.env.example` provides placeholder configuration and is intended to be committed.
- `.gitignore` protects `.env`.
- `requirements.txt` includes Django, psycopg and python-decouple dependencies.
- Old `config/settings.py` was deleted after splitting settings.

### Database

- PostgreSQL is configured as the Django database backend.
- Database connection verified using Django shell.
- Executed SQL:
  `SELECT current_database(), current_user;`
- Verified result:
  `('job_tracker_db', 'postgres')`
- Native `dbshell` verification remains pending because Windows `psql` is not installed.
- No migrations have been executed.
- Initial built-in migrations remain unapplied intentionally.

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
- Django system checks passed for development and production settings.

## Documentation

- `README.md`: Initial project skeleton created and committed.
- `docs/api-design.md`: REST API contract completed in S02.
- `docs/request-lifecycle.md`: Django request/response lifecycle documented in S03 and updated during S04.
- Request lifecycle documentation includes middleware request and response processing, with response middleware executing in reverse order.
- S01 learning notes: Maintained separately, outside the repository.
- S02 learning notes: Maintained separately, outside the repository.
- S03 learning notes: Maintained separately, outside the repository.
- S04 learning notes: Prepared separately, outside the repository.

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
- Split settings architecture: base, dev and prod.
- Environment configuration uses python-decouple.
- PostgreSQL selected as the project database.
- Secrets must not be committed to Git.
- `.env.example` is maintained as a safe configuration template.
- No migrations should be run before implementing the custom user model in S05.

## Git history

- S01 and S02 work committed previously.
- S03 commit:
  - Hash: `6b62e5b`
  - Message: `feat: initialize Django project and health endpoint`
  - Files changed: 32
- S04 configuration changes committed locally.
- S04 commit hash and exact message: Not recorded.
- S04 changes included split settings, environment configuration, PostgreSQL setup, dependency updates and documentation changes.
- Push status: Not confirmed.

## Known issues / TODO

- Optionally install PostgreSQL `psql` client on Windows to enable `python manage.py dbshell`.
- Confirm `MEDIA_URL` configuration in base settings if not already configured.
- Verify Django REST Framework configuration in a later session.
- Do not run migrations before S05 custom user model implementation.

## Weak topics from reviews

- Explain the Django request/response lifecycle in a precise technical sequence.
- Distinguish authentication from authorization.
- Distinguish middleware responsibilities from application business logic.
- Explain middleware request and response execution order.
- Distinguish a generally valid REST design from the exact project API contract.
- Explain the difference between Django shell and dbshell.
- Explain why `.gitignore` alone does not guarantee secret security.

## Next session

S05 — Models, fields, relationships.