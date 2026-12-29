# PROJECT_STATE.md

Last updated: 2026-12-28 after session S08

## Progress

- Sessions completed: S01, S02, S03, S04, S05, S06, S07, S08
- Current session: S09
- Current milestone: M2 Data layer and admin
- Next milestone: M3 REST API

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
- `apps/accounts/`: Accounts application.
- `apps/companies/`: Companies application.
- `apps/applications/`: Applications application.
- `apps/applications/queries.py`: Application QuerySet retrieval and optimization functions.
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
- Initial project migrations have been generated and applied.
- Accounts initial migration applied.
- Applications initial migration and source backfill migration applied.
- Companies migrations 0001 through 0005 applied.
- Built-in Django migrations applied.
- `showmigrations` confirmed project migration status.
- `makemigrations --check --dry-run` returned:
  `No changes detected`.

### Migration work — S06

- Created and committed initial migrations for accounts, companies and applications.
- Added fields to the Company model and inspected generated SQL using `sqlmigrate`.
- Practised reversing a companies migration and subsequently applying migrations forward again.
- Wrote a data migration to backfill empty application source values.
- Data migration uses `apps.get_model()` to access the historical Application model.
- Database alias is obtained through `schema_editor.connection.alias`.
- Backfill uses a filtered QuerySet update:
  `filter(source="").update(source="other")`.
- Reverse operation uses `migrations.RunPython.noop`.
- Reason: changing every `"other"` value back to an empty string would corrupt records that originally had a valid `"other"` source.
- Verified the backfill against practice records.
- Understood migration dependencies, historical models, idempotency, conflicts and production migration risks.
- Understood staged migration strategy for adding a non-null field to a populated table.
- Migration files and related state changes committed and pushed.

### ORM work — S07

- Studied ORM CRUD operations:
  - `create()`, `save()`, `get()`, `filter()`, `exclude()`
  - `update()`, `delete()`
  - `get_or_create()`, `update_or_create()`
  - `bulk_create()`
- Studied field lookups:
  - `icontains`
  - `gte`
  - `range`
  - `in`
- Studied QuerySet chaining, lazy evaluation, slicing and ordering.
- Studied `values()`, `values_list()`, `exists()` and `count()`.
- Practised distinguishing QuerySets from model instances and other return types.
- Understood that `get()` executes immediately and raises `DoesNotExist` or `MultipleObjectsReturned` when appropriate.
- Understood that `update()` performs a direct SQL update and bypasses model `save()` methods and save signals.
- Understood that `save()` does not automatically call `full_clean()`.
- Practised inspecting QuerySet SQL with `str(qs.query)`.
- Practised inspecting executed SQL using `connection.queries`.
- Observed the model's default ordering in generated SELECT statements.

### S07 seed data

- Created and verified 2 practice users.
- Created 10 companies, 5 owned by each practice user.
- Created 30 applications, 15 owned by each practice user.
- Verified that application owners and company owners match.
- Verified zero ownership mismatches.
- Used Django shell for data creation and verification.
- Practised correcting invalid `bulk_create()` input and foreign-key assignment syntax.
- Temporary practice records were used for SQL inspection and cleanup.

### QuerySet optimization — S08

- Studied the N+1 query problem and its impact on database performance.
- Understood `select_related()` for single-valued relationships, including ForeignKey and OneToOneField.
- Understood `prefetch_related()` for multi-valued relationships, including reverse ForeignKey and ManyToManyField.
- Studied `Prefetch` objects for customized related-object retrieval and `to_attr`.
- Studied `only()` and `defer()` for deferred field loading.
- Understood that accessing deferred fields can trigger additional queries and introduce N+1 behaviour.
- Compared `count()`, `len()` and `exists()`.
- Studied `iterator()` and chunked QuerySet processing.
- Studied bulk operations including `bulk_create()`, `bulk_update()` and `update()`.
- Understood that bulk operations do not call individual model instances' `save()` methods.
- Practised measuring query counts using `connection.queries` and `reset_queries()`.
- Studied Django Debug Toolbar and `assertNumQueries()` for query inspection and automated query-count verification.

#### S08 project implementation

- Created `apps/applications/queries.py`.
- Implemented `list_applications()`:
  - Returns `Application.objects.all()`.
  - Reproduces the N+1 problem when accessing each application's related company.
- Implemented `list_applications_optimized()`:
  - Returns `Application.objects.select_related("company")`.
  - Retrieves applications and their related companies through a SQL JOIN.
- Both functions return lazy QuerySets.
- Existing model ordering is preserved.
- Verified both implementations using Django shell.
- Tested with 35 application records.

#### S08 query measurements

- Unoptimized implementation:
  - 1 query to retrieve applications.
  - 35 additional queries to retrieve related companies.
  - Total: 36 queries.
- Optimized implementation:
  - 1 SQL query using `select_related("company")`.
  - Total: 1 query.
- Query count reduced from 36 to 1.
- Approximate query-count reduction: 97.2%.
- Used `reset_queries()` before independent measurements to avoid cumulative query-count errors.
- Verified that both implementations return the same application data.
- Understood that a constant query count does not automatically guarantee constant response time or low memory usage.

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
- Source defaults to `Source.OTHER`.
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

### Tests and CI

- Automated tests: Not implemented yet.
- CI: Not configured yet.
- Manual endpoint verification completed using Postman.
- `python manage.py check` previously passed with:
  `System check identified no issues (0 silenced).`

## Documentation

- `README.md`: Initial project skeleton created and committed.
- `docs/api-design.md`: REST API contract completed in S02.
- `docs/request-lifecycle.md`: Django request/response lifecycle documented in S03 and updated during S04.
- Request lifecycle documentation includes middleware request and response processing, with response middleware executing in reverse order.
- `docs/performance.md`: S08 application QuerySet optimization exercise documented.
- Performance documentation records the N+1 problem, both implementations, measured query counts and the 97.2% reduction.
- S01 learning notes: Maintained separately, outside the repository.
- S02 learning notes: Maintained separately, outside the repository.
- S03 learning notes: Maintained separately, outside the repository.
- S04 learning notes: Prepared separately, outside the repository.
- S05 learning notes: Maintained separately, outside the repository.
- S06 learning notes: Prepared separately, outside the repository.
- S07 learning notes: Prepared separately, outside the repository.
- S07 ORM SQL practice: `notes/queries.md`, maintained in the separate learning-notes directory.
- S08 learning notes: Prepared separately, outside the repository.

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
- Data migrations use historical models through `apps.get_model()`.
- Data migrations should be scoped carefully and tested against existing records.
- Reusable application QuerySet retrieval logic is maintained in `apps/applications/queries.py`.
- `select_related()` is used for application-to-company retrieval to avoid N+1 queries.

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
- S06 commit:
  - Hash: `2cc4b66`
  - Message: `feat: add initial database migrations and source backfill`
  - Changes include initial migrations, data migration and project state updates.
  - Push confirmed by reported Git status.
- S07 commit:
  - Hash: `76259e4`
  - Message: `docs: complete S07 ORM CRUD and QuerySet practice`
  - Changes: 3 files changed, 89 insertions(+), 40 deletions(-)
  - Commit confirmed locally.
- S08 commit:
  - Hash: `088c496`
  - Message: `perf: optimize application queryset with select_related`
  - Changes: 3 files changed, 167 insertions(+), 4 deletions(-)
  - Includes `PROJECT_STATE.md`, `apps/applications/queries.py` and `docs/performance.md`.
  - Commit confirmed locally.

- Latest Git status:
  - Not rechecked after the S08 commit.
  - Push status: Not confirmed.

## Known issues / TODO

- Optionally install PostgreSQL `psql` client on Windows to enable `python manage.py dbshell`.
- Confirm `MEDIA_URL` configuration in base settings if not already configured.
- Verify Django REST Framework configuration in a later session.
- Automated tests and CI remain to be implemented.
- Verify query counts for future list endpoints using `assertNumQueries()`.
- Continue with advanced ORM aggregation, expressions and transactions in S09.

## Weak topics from reviews

- Explain the Django request/response lifecycle in a precise technical sequence.
- Distinguish authentication from authorization.
- Distinguish middleware responsibilities from application business logic.
- Explain middleware request and response execution order.
- Distinguish a generally valid REST design from the exact project API contract.
- Explain the difference between Django shell and dbshell.
- Explain why `.gitignore` alone does not guarantee secret security.
- Explain the difference between model-level deletion behaviour and API exception handling.
- Remember that `save()` does not automatically call `full_clean()`.
- Distinguish `bulk_update()` from instance-level `save()`.
- Explain QuerySet evaluation and caching nuances precisely.
- Avoid introducing additional queries through deferred field access with `only()` and `defer()`.
- Distinguish SQL JOIN behaviour from separate-query prefetching.

## Next session

S09 — Advanced ORM: Aggregation, Expressions and Transactions.