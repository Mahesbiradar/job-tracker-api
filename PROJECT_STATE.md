# PROJECT_STATE.md

Last updated: 2026-12-24 after session S05

## Progress

- Sessions completed: S01, S02, S03, S04, S05
- Current session: S06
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
- `AUTH_USER_MODEL = "accounts.User"` is configured in `base.py`.
- `DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"` is configured.

### Database

- PostgreSQL is configured as the Django database backend.
- Database connection verified using Django shell.
- Executed SQL:
  `SELECT current_database(), current_user;`
- Verified result:
  `('job_tracker_db', 'postgres')`
- Native `dbshell` verification remains pending because Windows `psql` is not installed.
- No migrations have been executed.
- No project migration files have been generated.
- Initial built-in migrations remain unapplied intentionally.

### Endpoints implemented

- GET `/api/v1/health/`
  - Returns `{"status": "ok"}`
  - Verified using Postman.
  - HTTP 200 OK.

### Models and business rules

#### User — `apps/accounts/models.py`

- Custom User model extends `AbstractUser`.
- Email is unique and configured as `USERNAME_FIELD`.
- Inherited username field is removed using `username = None`.
- `full_name` is a custom field.
- `role` uses `TextChoices` with `user` and `admin`.
- `created_at` uses `auto_now_add=True`.
- `is_active`, `is_staff`, and `is_superuser` are inherited from `AbstractUser`.
- Custom `UserManager` extends `BaseUserManager`.
- `create_user()` normalizes email and hashes passwords using `set_password()`.
- `create_superuser()` validates staff, superuser and admin-role settings.
- `REQUIRED_FIELDS = ["full_name"]`.

#### Company — `apps/companies/models.py`

- Company belongs to a User through a ForeignKey.
- Owner deletion uses `CASCADE`.
- `related_name="companies"`.
- Fields: name, city, website, industry, notes and created_at.
- Owner and name are unique together using `unique_together`.
- Default ordering is newest first.
- Optional website and notes use `blank=True`.

#### Application — `apps/applications/models.py`

- Application belongs to a User through a ForeignKey.
- Owner deletion uses `CASCADE`.
- Application references Company through a ForeignKey using `PROTECT`.
- `related_name="applications"` is configured.
- Fields include job_title, job_link, source, status, salary_min, salary_max, applied_date, created_at and updated_at.
- Source and status use `TextChoices`.
- Salary fields and applied_date allow NULL and blank values.
- Salary check constraint ensures salary_max is not less than salary_min when both are present.
- Indexes:
  - owner + status
  - applied_date
- Default ordering is newest first.

#### InterviewRound — `apps/applications/models.py`

- InterviewRound is a separate model.
- It belongs to Application through a ForeignKey.
- Application deletion uses `CASCADE`.
- `related_name="rounds"`.
- Fields: round_type, scheduled_at, result, notes and created_at.
- Round type and result use `TextChoices`.
- `scheduled_at` and `result` are required.
- `__str__` displays the round type and application job title.

#### Business-rule implementation status

- Company deletion protection is represented by `PROTECT`.
- Application deletion cascades to its interview rounds.
- User deletion cascades to owned companies and applications.
- Salary minimum/maximum consistency is represented by a database check constraint.
- Additional business-rule validation, including applied-date rules, ownership validation and interview scheduling validation, remains for later sessions.

- Models are defined in Python but database tables have not yet been created because migrations have not been run.

### Tests and CI

- Automated tests: Not implemented yet.
- CI: Not configured yet.
- Manual endpoint verification completed using Postman.
- `python manage.py check` passes with:
  `System check identified no issues (0 silenced).`

## Documentation

- `README.md`: Initial project skeleton created and committed.
- `docs/api-design.md`: REST API contract completed in S02.
- `docs/request-lifecycle.md`: Django request/response lifecycle documented in S03 and updated during S04.
- Request lifecycle documentation includes middleware request and response processing, with response middleware executing in reverse order.
- S01 learning notes: Maintained separately, outside the repository.
- S02 learning notes: Maintained separately, outside the repository.
- S03 learning notes: Maintained separately, outside the repository.
- S04 learning notes: Prepared separately, outside the repository.
- S05 learning notes: Drafted separately, outside the repository; save status not confirmed.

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
- Custom user model configured before the first migration.
- Company deletion is protected while applications reference it.
- Application deletion cascades to its interview rounds.

## Git history

- S01 and S02 work committed previously.
- S03 commit:
  - Hash: `6b62e5b`
  - Message: `feat: initialize Django project and health endpoint`
  - Files changed: 32
- S04 configuration changes committed locally.
- S04 commit hash and exact message: Not recorded.
- S04 changes included split settings, environment configuration, PostgreSQL setup, dependency updates and documentation changes.
- S05 model and settings changes committed locally.
- S05 commit hash and exact message: Not recorded.
- Push status: Not confirmed.

## Known issues / TODO

- Optionally install PostgreSQL `psql` client on Windows to enable `python manage.py dbshell`.
- Confirm `MEDIA_URL` configuration in base settings if not already configured.
- Verify Django REST Framework configuration in a later session.
- Create and inspect initial migrations in S06.
- Do not run migrations until beginning the S06 migration exercises.

## Weak topics from reviews

- Explain the Django request/response lifecycle in a precise technical sequence.
- Distinguish authentication from authorization.
- Distinguish middleware responsibilities from application business logic.
- Explain middleware request and response execution order.
- Distinguish a generally valid REST design from the exact project API contract.
- Explain the difference between Django shell and dbshell.
- Explain why `.gitignore` alone does not guarantee secret security.
- Explain the difference between model-level deletion behaviour and API exception handling.

## Next session

S06 — Migrations.
