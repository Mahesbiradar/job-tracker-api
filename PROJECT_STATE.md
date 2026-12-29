# PROJECT_STATE.md

Last updated: 2026-12-29 after S09

## Progress

- Sessions completed: S01–S09
- Current session: S09 completed
- Next session: S10 — Django Admin Customization
- Current milestone: M2 Data layer and admin
- Next milestone: M3 REST API

## Environment

- Python: 3.12.10
- Virtual environment: `.venv`
- Django: 5.2.20
- Django REST Framework: Dependencies installed; further verification pending.
- Database: PostgreSQL
- Database name: `job_tracker_db`
- Database user: `postgres`
- PostgreSQL connectivity verified through Django shell.
- Native PostgreSQL `psql` CLI not installed on Windows.
- Repo URL: Not recorded.
- Deployed URL: Not deployed.

## Project configuration

- Django project package: `config`.
- Split settings: `base.py`, `dev.py`, `prod.py`.
- Environment configuration uses python-decouple.
- PostgreSQL settings are environment-based.
- `.env` is ignored by Git.
- `.env.example` provides placeholder configuration.
- `AUTH_USER_MODEL = "accounts.User"`.
- All three domain apps are registered.
- `manage.py` defaults to development settings.
- WSGI and ASGI default to production settings.

## Models

### User
- Custom User extends AbstractUser.
- Email is unique and used for login.
- Username field removed.
- Custom UserManager.
- Passwords hashed using set_password().
- Includes full_name, role and created_at.

### Company
- ForeignKey to User with CASCADE.
- Fields: name, city, website, industry, notes, created_at.
- Unique together: owner and name.
- Default ordering: newest first.

### Application
- ForeignKey to User with CASCADE.
- ForeignKey to Company with PROTECT.
- Fields: job_title, job_link, source, status, salary_min, salary_max, applied_date, created_at and updated_at.
- Source and status use TextChoices.
- Salary fields and applied_date are nullable.
- Salary check constraint ensures salary_max >= salary_min.
- Indexes: owner + status; applied_date.
- Default ordering: newest first.

### InterviewRound
- ForeignKey to Application with CASCADE.
- Fields: round_type, scheduled_at, result, notes and created_at.
- Round type and result use TextChoices.
- scheduled_at and result are required.

## Business rules

- Company deletion is protected while applications reference it.
- Application deletion cascades to interview rounds.
- User deletion cascades to owned records.
- Salary consistency is enforced through a database constraint.
- Applied-date, ownership, same-owner company validation, interview scheduling and status-transition validation remain for later implementation.

## S06 — Migrations

- Created and applied initial migrations.
- Inspected migration SQL using sqlmigrate.
- Practised reversing and reapplying migrations.
- Created a source backfill data migration.
- Used historical models with apps.get_model().
- Used schema_editor.connection.alias.
- Understood migration dependencies, reversibility and production migration risks.
- S06 commit: `2cc4b66`.

## S07 — ORM CRUD and QuerySets

- Studied create, save, get, filter, exclude, update and delete.
- Studied get_or_create and update_or_create.
- Practised bulk_create.
- Studied field lookups and QuerySet chaining.
- Understood lazy evaluation, slicing and ordering.
- Studied values, values_list, exists and count.
- Practised inspecting generated SQL and executed queries.
- Created seed data: 2 users, 10 companies and 30 applications.
- Verified ownership consistency.
- S07 commit: `76259e4`.

## S08 — QuerySet Optimization

- Studied N+1 queries.
- Studied select_related and prefetch_related.
- Studied Prefetch, only and defer.
- Studied iterator and bulk operations.
- Practised query measurement using connection.queries and reset_queries().
- Studied assertNumQueries and Django Debug Toolbar.

### S08 implementation

File: `apps/applications/queries.py`

- list_applications() reproduces the N+1 problem.
- list_applications_optimized() uses select_related("company").
- Both return lazy QuerySets.

### S08 measurements

- Unoptimized: 36 queries for 35 applications.
- Optimized: 1 query.
- Query reduction: approximately 97.2%.
- Documented in docs/performance.md.

S08 commit: `088c496`.

## S09 — Advanced ORM: Aggregation, Expressions and Transactions

### Concepts completed

- Q objects for complex filtering.
- F expressions for database-side calculations.
- aggregate() versus annotate().
- Count, Avg and Sum.
- Conditional aggregation using Q, Case and When.
- Subquery and OuterRef.
- TruncWeek.
- Raw SQL with parameters.
- Database indexes and query-plan awareness.
- transaction.atomic().
- Lost-update prevention using F expressions.
- Transaction rollback and autocommit behaviour.

### S09 project implementation

Created `apps/applications/stats.py`.

Implemented:

1. get_status_counts()
   - Returns all seven application statuses.
   - Scoped to the supplied user's applications.

2. applications_last_eight_weeks()
   - Groups applications by week using TruncWeek.
   - Returns eight chronological weekly entries.
   - Includes weeks with zero applications.

3. interview_to_offer_ratio()
   - Uses conditional aggregation.
   - Returns a numeric percentage.
   - Returns None when the denominator is zero.
   - Current-status calculation has a documented historical limitation: rejected applications that previously reached interview cannot be identified from current status alone.

4. average_days_application_to_first_interview()
   - Uses Subquery and OuterRef to find the earliest interview round.
   - Uses ORM expressions and Avg() for database-side calculation.
   - Uses applied_date as the starting date.
   - Returns None when there are no eligible applications.

5. get_dashboard_stats()
   - Combines the dashboard statistics.

### S09 transaction integration

Created `apps/applications/services.py`.

Implemented create_application_and_interview_rounds():

- Accepts application_data and rounds_data.
- Creates the Application.
- Creates associated InterviewRound records.
- Wraps all writes inside transaction.atomic().
- Returns the created application.
- Empty rounds_data is supported.

### S09 verification

Successful test:
- Created application SDE-3.
- Created three interview rounds.

Failure test:
- Attempted to create SDE-4 with scheduled_at=None for the third round.
- PostgreSQL raised IntegrityError.
- Application SDE-4 did not exist afterward.
- InterviewRound count for SDE-4 was zero.
- Verified transaction rollback.

Dashboard test:
- Tested with user ID 5.
- Total applications: 15.
- Status counts:
  - wishlist: 2
  - applied: 4
  - screening: 2
  - interview: 3
  - offer: 1
  - rejected: 2
  - withdrawn: 1
- Interview-to-offer percentage: 25.0.
- Average days to first interview: None.
- Weekly statistics: eight chronological entries.
- Diagnostic confirmed zero interview rounds, explaining the None result.

### S09 Git commit

- Hash: `194b590`
- Message: `feat: add advanced ORM dashboard statistics and atomic application creation`
- Files changed:
  - PROJECT_STATE.md
  - apps/applications/services.py
  - apps/applications/stats.py
- Commit confirmed locally.
- Latest reported Git status: clean working tree, one commit ahead of origin/main.
- Push not confirmed.

## Endpoints implemented

- GET `/api/v1/health/`
  - Returns `{"status": "ok"}`.
  - Verified using Postman.
  - HTTP 200.

## Tests and CI

- Automated tests not implemented yet.
- CI not configured yet.
- Manual endpoint and ORM verification completed.
- Query-count tests remain for future endpoint implementation.

## Documentation and learning notes

- README.md: Initial project skeleton.
- docs/api-design.md: REST API contract.
- docs/request-lifecycle.md: Django request/response lifecycle.
- docs/performance.md: S08 optimization exercise.
- Learning notes S01–S09 maintained separately outside the repository.

## Decisions

- API versioning: URL Path Versioning using /api/v1/.
- Pagination: Page-number for applications and companies; cursor for status history.
- Pagination: 20 default, 100 maximum.
- Throttling: login 5/min, anonymous 20/min, authenticated 200/min.
- PostgreSQL selected.
- Custom user model configured before initial migration.
- Company deletion protected using PROTECT.
- Application deletion cascades to interview rounds.
- Reusable application retrieval functions maintained in queries.py.
- Application creation with interview rounds uses transaction.atomic().

## Git history

- S03: `6b62e5b` — feat: initialize Django project and health endpoint
- S04: Commit hash and exact message not recorded.
- S05: Commit hash and exact message not recorded.
- S06: `2cc4b66` — feat: add initial database migrations and source backfill
- S07: `76259e4` — docs: complete S07 ORM CRUD and QuerySet practice
- S08: `088c496` — perf: optimize application queryset with select_related
- S09: `194b590` — feat: add advanced ORM dashboard statistics and atomic application creation

## Known issues / TODO

- Optionally install PostgreSQL psql client on Windows.
- Confirm MEDIA_URL configuration.
- Verify Django REST Framework configuration.
- Implement automated tests and CI.
- Verify query counts for future list endpoints using assertNumQueries().
- Add the remaining API functionality according to the syllabus.
- Consider adding historical status tracking before claiming a fully accurate interview-to-offer conversion rate.

## Weak topics from reviews

- Explain the Django request/response lifecycle precisely.
- Distinguish authentication from authorization.
- Explain middleware ordering.
- Distinguish model deletion from API exception handling.
- Remember save() does not automatically call full_clean().
- Explain bulk operations versus instance-level save().
- Explain QuerySet evaluation and caching.
- Distinguish SQL JOIN from prefetching.
- Explain annotate versus aggregate with precise project examples.
- Explain the limits of F expressions in concurrency control.
- Understand transaction boundaries and nested atomic blocks.

## Next session

S10 — Django Admin Customization.
