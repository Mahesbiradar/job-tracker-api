# PROJECT_STATE.md

Last updated: 2027-01-02 after S13

## Progress

- Sessions completed: S01–S13
- Current session: S13 completed
- Next session: S14 — Middleware
- Current milestone: M2 — Data layer and admin
- Next milestone: M3 — REST API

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
- Repo URL: `https://github.com/Mahesbiradar/job-tracker-api`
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
- Applied-date validation is implemented in the S13 ApplicationForm only; equivalent API validation remains for S16.
- Ownership enforcement, same-owner company validation, interview scheduling and status-transition validation remain for later implementation.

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
- Push not confirmed at the time.

## S10 — Django Admin Customization

### Concepts completed

- admin.site.register()
- ModelAdmin and model registration decorators.
- list_display.
- list_filter.
- search_fields and relationship traversal using `__`.
- TabularInline and related object management.
- Custom admin actions.
- readonly_fields.
- fieldsets.
- Admin permissions.
- has_view_permission().
- has_add_permission().
- has_change_permission().
- has_delete_permission().
- is_staff versus is_superuser.
- User permissions and Django Groups.
- Model-level versus object-level permissions.
- UserAdmin and custom User model administration.

### S10 project implementation

#### 1. User registration

File: `apps/accounts/admin.py`

- Registered the custom User model.
- Used default ModelAdmin registration.
- Reviewed Django UserAdmin and its specialized user-management functionality.
- Additional UserAdmin customization was not required by the S10 Build task.

#### 2. Company admin

File: `apps/companies/admin.py`

- Registered Company.
- Created CompanyAdmin.
- Configured list_display for company information.
- Configured search_fields for name and city.
- Configured list_filter for industry.

#### 3. Application admin

File: `apps/applications/admin.py`

- Registered Application using a ModelAdmin configuration.
- Configured list_display:
  - job_title
  - company
  - owner
  - status
  - source
  - applied_date
- Configured list_filter:
  - status
  - source
  - company
- Configured search_fields:
  - job_title
  - company__name
  - owner__email
- Configured readonly_fields:
  - created_at
  - updated_at
- Organized fields into:
  - Job Information
  - Application Details
  - Salary Information
  - System Information

#### 4. InterviewRound inline

- Created InterviewRoundInline using admin.TabularInline.
- Set model = InterviewRound.
- Set extra = 1.
- Attached the inline to ApplicationAdmin.
- Kept InterviewRound independently registered.
- Verified existing interview rounds appear inside the Application change page.
- Verified additional interview rounds can be managed through the inline.

#### 5. Custom admin action

Implemented mark_as_rejected.

- Added a custom admin action with a descriptive label.
- Checks application status against ALLOWED_TO_REJECT.
- Eligible statuses:
  - applied
  - screening
  - interview
- Changes eligible applications to rejected.
- Skips invalid status transitions.
- Uses instance-level save() rather than QuerySet.update().
- Uses save(update_fields=["status", "updated_at"]).
- Explicitly includes updated_at so auto_now is processed and persisted.
- Uses transaction.atomic() around database updates.
- Sends success and warning messages after the transaction block.
- Reports updated and skipped application counts.
- Respects the project's BR5 transition rules.

### S10 verification

- All four models appeared in Django Admin.
- Application changelist displayed configured columns.
- Company-name and owner-email searches tested successfully.
- Application filters tested.
- Application fieldsets displayed correctly.
- created_at and updated_at displayed as read-only.
- InterviewRound inline verified on the Application change page.
- Standalone InterviewRound admin page verified.
- Admin action tested with eligible and ineligible statuses.
- Success and warning messages verified.
- `python manage.py check` passed:
  `System check identified no issues (0 silenced).`

### S10 Git commits

1. Hash: `fafa146`
   Message: `feat: register project models in Django admin`

2. Hash: `9fddb51`
   Message: `feat: customize Django admin and add validated application action`

Both commits were confirmed locally.

Latest reported Git status before the second commit:
- Branch: main.
- Branch was ahead of origin/main by one commit.
- After the second commit, the latest Git status was not separately confirmed.
- Push not confirmed.

## S11 — URL Routing, Function-Based Views and Reverse URLs

### Concepts completed

- path, re_path and include.
- Path converters.
- Named URLs and namespaces.
- reverse().
- HttpRequest, HttpResponse and JsonResponse.
- Handling GET and POST manually.
- Returning HTTP status codes.
- Function-based views and their role in Django's request/response lifecycle.
- Ownership filtering and 404 behaviour for resources belonging to another user.
- CSRF middleware behaviour versus view-level HTTP method restrictions.

### S11 project implementation

Implemented plain Django JSON endpoints for companies without using DRF.

Files changed:

- `apps/companies/urls.py` — created.
- `apps/companies/views.py` — modified.
- `config/urls.py` — modified.
- `config/views.py` — modified.

Implementation covered:

- Company list endpoint.
- Company detail endpoint.
- App-level URL configuration included under the versioned API URL structure.
- Named routes and company URL namespace.
- Function-based views returning JSON responses.
- Company ownership filtering in object retrieval to follow BR1 and return 404 for another user's company.
- Plain Django request/response handling before introducing DRF abstractions.

### S11 verification

- Company JSON endpoints implemented and tested manually.
- `python manage.py check` run successfully, as confirmed during the session.
- S11 learning notes saved separately outside the repository.

### S11 Git commit

- Hash: `54e549f`
- Message: `feat: add Django company JSON endpoints`
- Files changed:
  - `apps/companies/urls.py`
  - `apps/companies/views.py`
  - `config/urls.py`
  - `config/views.py`
- Commit confirmed locally.
- Push to `origin/main` confirmed successfully.
- Branch: `main`.
- Remote advanced from `35f5f32` to `54e549f`.

## S12 — Class-based Views

### Concepts completed

- Django's base View class.
- HTTP method dispatch through dispatch().
- HTTP method handlers such as get() and post().
- 405 Method Not Allowed behaviour when a handler is unavailable.
- as_view() and how it returns a callable for URL configuration.
- setup() and initialization of a view instance with request and URL arguments.
- Generic class-based views:
  - ListView
  - DetailView
  - CreateView
  - UpdateView
  - DeleteView
- Mixins and Python Method Resolution Order (MRO).
- LoginRequiredMixin and its position in the inheritance list.
- get_queryset() for dynamic queryset filtering and ownership restrictions.
- Overriding render_to_response() to return JSON instead of the default template response.

### S12 project implementation

Reimplemented the S11 company list and detail endpoints using class-based views while retaining the original function-based views for comparison.

Files changed:

- `apps/companies/views.py` — modified.
- `apps/companies/urls.py` — modified.
- `PROJECT_STATE.md` — updated.

#### 1. Reusable authentication mixin

Implemented `JsonLoginRequiredMixin` inheriting from Django's `LoginRequiredMixin`.

- Overrode handle_no_permission().
- Returns a JSON response when authentication fails.
- Uses HTTP 401 for unauthenticated requests.
- Centralizes authentication failure handling and JSON response formatting for reusable CBVs.

#### 2. CompanyListView

Implemented CompanyListView using ListView.

- Uses Company as its model.
- Overrides get_queryset() to restrict companies to `owner=self.request.user`.
- Uses values() to retrieve the required company fields:
  - id
  - name
  - industry
- Overrides render_to_response() to return a JSON response containing the company list.
- Inherits JsonLoginRequiredMixin before ListView so authentication handling takes precedence in the MRO.

#### 3. CompanyDetailView

Implemented CompanyDetailView using DetailView.

- Uses Company as its model.
- Sets `pk_url_kwarg = "company_id"` to match the URL parameter.
- Overrides get_queryset() to restrict object retrieval to the authenticated user's companies.
- Returns JSON containing the company's id and name through render_to_response().
- Returns 404 when the requested company does not exist or belongs to another user.
- Inherits the reusable JSON authentication mixin.

#### 4. URL configuration

File: `apps/companies/urls.py`

- Routes company list requests to `CompanyListView.as_view()`.
- Routes company detail requests to `CompanyDetailView.as_view()`.
- Retains the original FBV route definitions as comments for comparison.
- CBV routes are active.
- Company URL namespace remains in place.

#### 5. Function-based view comparison

- Original S11 company FBVs were retained in `apps/companies/views.py`.
- CBVs are active in the URL configuration.
- The two approaches can be compared without losing the earlier implementation.
- The switch from FBV to CBV does not inherently improve database performance; query design, query count, indexes and optimization remain the relevant factors.

### S12 verification

- Company list endpoint manually tested with an authenticated user.
- List response returned the authenticated user's companies.
- Company detail endpoint manually tested.
- Own company detail returned HTTP 200.
- Another user's company returned HTTP 404.
- Nonexistent company returned HTTP 404.
- Unauthenticated list request returned HTTP 401, as reported during the session.
- `python manage.py check` passed, as reported during the session.
- JSON responses were verified manually.
- Automated tests have not yet been added.

### S12 learning notes

- Notes prepared for `notes/S12-class-based-views.md`.
- Topics covered:
  - Definition
  - Why it matters
  - How CBVs were used in the project
  - Common mistakes
  - Key code pattern

### S12 interview preparation

- Compared FBVs and CBVs.
- Explained as_view(), setup() and dispatch().
- Explained mixins and MRO.
- Explained get_queryset() and ownership filtering.
- Distinguished authentication from authorization.
- Reviewed reusable authentication handling through a custom mixin.

### S12 Git status

- S12 commit confirmed locally.
- Commit message: `feat: add company class-based views`
- Push to `origin/main`: Confirmed after successful push.
- Working tree: Clean.
- Branch: `main`, up to date with `origin/main`.

## S13 — Forms and Validation (light)

### Concepts completed

- `forms.Form` versus `forms.ModelForm`.
- Explicit ModelForm field selection using `Meta.fields`.
- Bound forms and `is_valid()`.
- `cleaned_data` and `errors`.
- Field-level validation using `clean_<field>()`.
- Cross-field validation using `clean()`.
- `ValidationError` and `add_error()`.
- The purpose of calling `super().clean()` in a ModelForm.
- CSRF integration with HTML forms.
- Why DRF serializers are used for API input and output instead of Django forms.

### S13 project implementation

File: `apps/applications/forms.py`

Created `ApplicationForm` using `forms.ModelForm`.

- Uses the `Application` model.
- Explicitly exposes company, job_title, job_link, source, status, salary_min, salary_max and applied_date.
- Excludes `owner` from user-editable form fields.
- Implements negative `salary_min` validation in `clean_salary_min()`.
- Implements BR2 in `clean()`: `salary_max` cannot be below `salary_min`.
- Implements BR3 in `clean()`: applied_date is required unless status is wishlist.
- Rejects future applied dates in `clean()`.
- Calls `super().clean()` and returns cleaned data.
- Kept as a reference for serializer validation in S16; API validation is not implemented by this form.

### S13 verification

- Tested six validation scenarios through Django shell.
- Valid applied application with today's date: accepted.
- Wishlist application without applied_date: accepted.
- Future applied_date: rejected with a field-specific error.
- Missing applied_date for a non-wishlist status: rejected with a field-specific error.
- Negative minimum salary: rejected.
- Maximum salary below minimum salary: rejected.
- Corrected duplicate applied-date errors by performing the conditional required-date and future-date checks in `clean()`.
- Used salary values within the model field's configured precision during final tests.
- Tested the effect of temporarily removing `super().clean()`; custom BR2/BR3 checks still ran in the tested cases. Restored `super().clean()` afterward.
- `python manage.py check` passed: `System check identified no issues (0 silenced).`

### S13 learning notes and interview preparation

- Prepared notes content for `notes/S13-forms-and-validation.md`; saving the notes file has not been confirmed.
- Reviewed Form versus ModelForm, `is_valid()`, `clean()` versus `clean_<field>()`, ValidationError, CSRF and serializers.
- Completed scenario and tricky follow-up questions.
- Explained why serializer validation must independently enforce API business rules.

### S13 Git status

- `apps/applications/forms.py` is a new untracked file in the latest reported Git status.
- `PROJECT_STATE.md` was modified.
- `python manage.py check` passed.
- S13 commit and push have not been confirmed.
- The temporary root-level `s13_exercise2.py` was intended to be removed; the latest reported Git status did not list it.

## Endpoints implemented

- GET `/api/v1/health/`
  - Returns `{"status": "ok"}`.
  - Verified using Postman.
  - HTTP 200.

- Company list and detail JSON endpoints implemented under the versioned API URL structure.
  - Initially implemented using plain Django function-based views in S11.
  - Reimplemented using class-based views in S12.
  - CBV routes are currently active.
  - Original FBVs retained for comparison.
  - No DRF used for these company endpoints yet.

## Tests and CI

- Automated tests not implemented yet.
- CI not configured yet.
- Manual endpoint, ORM and admin verification completed.
- S11 and S12 company endpoints manually tested.
- Query-count tests remain for future endpoint implementation.

## Documentation and learning notes

- README.md: Initial project skeleton.
- docs/api-design.md: REST API contract.
- docs/request-lifecycle.md: Django request/response lifecycle.
- docs/performance.md: S08 optimization exercise.
- S01–S12 learning notes maintained separately outside the repository.
- S10 notes: `notes/S10-django-admin-customization.md`.
- S11 notes: `notes/S11-url-routing-function-based-views.md`.
- S12 notes: `notes/S12-class-based-views.md`.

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
- Admin bulk rejection uses instance-level save() to preserve save behaviour and updated_at handling.
- Admin bulk rejection uses transaction.atomic() for transaction safety.
- Company JSON endpoints introduced using plain Django FBVs in S11, before DRF implementation.
- Company JSON endpoints reimplemented using CBVs in S12.
- Original company FBVs retained for comparison.
- Reusable JsonLoginRequiredMixin provides authentication handling and JSON 401 responses for CBVs.
- Company CBVs use get_queryset() for ownership filtering.

## Git history

- S03: `6b62e5b` — feat: initialize Django project and health endpoint
- S04: Commit hash and exact message not recorded.
- S05: Commit hash and exact message not recorded.
- S06: `2cc4b66` — feat: add initial database migrations and source backfill
- S07: `76259e4` — docs: complete S07 ORM CRUD and QuerySet practice
- S08: `088c496` — perf: optimize application queryset with select_related
- S09: `194b590` — feat: add advanced ORM dashboard statistics and atomic application creation
- S10: `fafa146` — feat: register project models in Django admin
- S10: `9fddb51` — feat: customize Django admin and add validated application action
- S11: `54e549f` — feat: add Django company JSON endpoints
- S12: commit hash not recorded in this state file — feat: add company class-based views

## Known issues / TODO

- Optionally install PostgreSQL psql client on Windows.
- Confirm MEDIA_URL configuration.
- Verify Django REST Framework configuration.
- Implement automated tests and CI.
- Verify query counts for future list endpoints using assertNumQueries().
- Add the remaining API functionality according to the syllabus.
- Consider adding historical status tracking before claiming a fully accurate interview-to-offer conversion rate.
- Replace the missing S12 commit hash in Git history after checking `git log --oneline`.
- Confirm the S13 commit and push after staging `apps/applications/forms.py` and `PROJECT_STATE.md`.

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
- Explain the difference between model-level and object-level permissions.
- Understand how auto_now interacts with update_fields.
- Understand that transaction.atomic() does not automatically prevent concurrency races.
- Continue practising precise explanations of MRO and the order in which mixin methods are resolved.
- Explain as_view(), setup() and dispatch() in the correct request lifecycle order.

## Next session

S14 — Middleware.


