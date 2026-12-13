# API Design

## Overview

This document defines the REST API endpoints for the **Job Application Tracker API** (all routes prefixed under `/api/v1/`). All error responses follow a standardized JSON structure: `{ "detail": "...", "code": "...", "errors": {...} }`.

## HTTP Contract

| Section | Method | Path | Purpose | Auth | Success | Error Codes | Request Body | Idempotent |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1. Health | `GET` | `/api/v1/health/` | Liveness check | No | `200` | `503` | No | Yes |
| 2. Authentication | `POST` | `/api/v1/auth/register/` | Create account | No | `201` | `400`, `409`, `500` | Yes | No |
| 2. Authentication | `POST` | `/api/v1/auth/login/` | Get access + refresh tokens | No | `200` | `400`, `401` | Yes | No |
| 2. Authentication | `POST` | `/api/v1/auth/refresh/` | Refresh access token | No | `200` | `400`, `401`, `500` | Yes | No |
| 2. Authentication | `POST` | `/api/v1/auth/logout/` | Blacklist refresh token | Yes | `200` | `400`, `401` | Yes | No |
| 2. Authentication | `GET` | `/api/v1/auth/me/` | View own profile | Yes | `200` | `401`, `404` | No | Yes |
| 2. Authentication | `PATCH` | `/api/v1/auth/me/` | Update own profile | Yes | `200` | `400`, `401`, `404` | Yes | Not guaranteed |
| 3. Companies | `GET` | `/api/v1/companies/` | View own companies | Yes | `200` | `401` | No | Yes |
| 3. Companies | `POST` | `/api/v1/companies/` | Create companies | Yes | `201` | `400`, `401`, `409` | Yes | No |
| 3. Companies | `GET` | `/api/v1/companies/{id}/` | View specific company | Yes | `200` | `401`, `404` | No | Yes |
| 3. Companies | `PATCH` | `/api/v1/companies/{id}/` | Update specific company | Yes | `200` | `400`, `401`, `404`, `409` | Yes | Not guaranteed |
| 3. Companies | `DELETE` | `/api/v1/companies/{id}/` | Delete company | Yes | `204` | `401`, `404`, `409` | No | Yes |
| 4. Applications | `GET` | `/api/v1/applications/` | Get all own applications | Yes | `200` | `401` | No | Yes |
| 4. Applications | `POST` | `/api/v1/applications/` | Create application | Yes | `201` | `400`, `401` | Yes | No |
| 4. Applications | `GET` | `/api/v1/applications/{id}/` | View specific application | Yes | `200` | `401`, `404` | No | Yes |
| 4. Applications | `PATCH` | `/api/v1/applications/{id}/` | Update specific application | Yes | `200` | `400`, `401`, `404` | Yes | Not guaranteed |
| 4. Applications | `DELETE` | `/api/v1/applications/{id}/` | Delete specific application | Yes | `204` | `401`, `404` | No | Yes |
| 4. Applications | `POST` | `/api/v1/applications/{id}/change-status/` | Validated status transition | Yes | `200` | `400`, `401`, `404` | Yes | No |
| 5. Interview Rounds | `GET` | `/api/v1/applications/{id}/rounds/` | List rounds | Yes | `200` | `401`, `404` | No | Yes |
| 5. Interview Rounds | `POST` | `/api/v1/applications/{id}/rounds/` | Add rounds | Yes | `201` | `400`, `401`, `404` | Yes | No |
| 5. Interview Rounds | `GET` | `/api/v1/rounds/{id}/` | Get round details | Yes | `200` | `401`, `404` | No | Yes |
| 5. Interview Rounds | `PATCH` | `/api/v1/rounds/{id}/` | Update round details | Yes | `200` | `400`, `401`, `404` | Yes | Not guaranteed |
| 5. Interview Rounds | `DELETE` | `/api/v1/rounds/{id}/` | Delete round | Yes | `204` | `401`, `404` | No | Yes |
| 6. Status History | `GET` | `/api/v1/applications/{id}/history/` | Status history | Yes | `200` | `401`, `404` | No | Yes |
| 7. Statistics | `GET` | `/api/v1/stats/summary/` | Dashboard numbers | Yes | `200` | `401` | No | Yes |
| 8. API Documentation | `GET` | `/api/v1/docs/` | Swagger UI | No | `200` | `500` | No | Yes |


**429 Too Many Requests — Throttling Responses**

The API returns `429 Too Many Requests` when a client exceeds the applicable rate limit:

- **Login:** `429` when the login throttle is exceeded.
- **Anonymous endpoints:** `429` when the anonymous throttle is exceeded.
- **Authenticated endpoints:** `429` when the authenticated throttle is exceeded.

---

---

## API Conventions and Supporting Concepts

## API Versioning

The API uses **URL Path Versioning**, with all endpoints prefixed by `/api/v1/`:

```text
/api/v1/
```

- **Reason for this approach:** The version is visible in browser URLs, logs, and API documentation. Clients can test and integrate with the API without setting custom HTTP headers.
- **Handling future breaking changes:** Non-breaking additions, such as optional response fields, remain in `v1`. Breaking changes, such as removing fields or changing core workflows, are introduced in `/api/v2/`. The `v1` version remains active during the migration period.

## JSON Conventions

The API follows these JSON formatting conventions:

- Field names use `snake_case`.
- Dates use ISO 8601 format.
- Nullable fields are represented by JSON `null`.
- Collections are represented as JSON arrays.
- Error responses use the standardized error envelope defined in the overview.

## HATEOAS Awareness

API responses can include links to related resources or available actions. These links help clients discover relevant API resources and navigation options from a response.

# Note: This project acknowledges HATEOAS but does not implement a fully hypermedia-driven API.

For example:

```json
{
  "id": 102,
  "job_title": "SDE",
  "links": {
    "self": "/api/v1/applications/102/",
    "rounds": "/api/v1/applications/102/rounds/"
  }
}
```

## Pagination and Throttling

### Pagination

List endpoints return paginated responses to keep response payloads manageable and predictable.

| Endpoint / Resource | Pagination Style | Query Parameters | Notes |
| :--- | :--- | :--- | :--- |
| **Applications** (`/api/v1/applications/`) | Page-number | `?page=1&page_size=20` | Standard numbered navigation (`count`, `next`, `previous`, `results`). |
| **Companies** (`/api/v1/companies/`) | Page-number | `?page=1&page_size=20` | Standard numbered navigation (`count`, `next`, `previous`, `results`). |
| **Status History** | Cursor | `?cursor=<token>` | Helps prevent duplicate or skipped records when new status logs are inserted frequently. |

- **Default page size:** `20` items per page.
- **Maximum page size:** `100` items per page. Values of `page_size` above `100` are capped at `100`.

### Rate Limiting (Throttling)

The API applies request limits within defined time windows to help protect against abuse and brute-force attacks. When a client exceeds a limit, the API returns `429 Too Many Requests` with a `Retry-After` header.

| Scope | Rate Limit | Identifier | Purpose |
| :--- | :--- | :--- | :--- |
| **Login** (`/api/v1/auth/login/`) | `5 / minute` | Client IP | Helps prevent credential stuffing and brute-force login attempts. |
| **Anonymous** | `20 / minute` | Client IP | Helps protect public endpoints (such as health or registration) from spam. |
| **Authenticated** | `200 / minute` | User ID | Supports normal dashboard usage and rapid CRUD operations. |

---

## Project Requirements and Proposed Error-Handling Decisions


### Explicit Project Requirements (`PROJECT.md`)
* **Endpoint Paths, Methods & Auth:** All 26 method operations across 16 endpoint paths, HTTP methods, purposes, and authentication flags are strictly defined in Section 1.8 of `PROJECT.md`.
* **Ownership Isolation (`404`):** Per Business Rule **BR1**, accessing or modifying another user's record returns `404 Not Found` (rather than `403 Forbidden`) to prevent resource enumeration.
* **Company Deletion Conflict (`409`):** Per Business Rule **BR6**, attempting to delete a company that has linked applications explicitly requires a `409 Conflict` response.
* **Standardized Error Payload:** Every error response must return the JSON envelope `{ "detail": "...", "code": "...", "errors": {...} }`.

### Proposed Design & Error-Handling Decisions
* **HTTP Status Codes (`200`, `201`, `204`, `400`, `401`, `500`, `503`):** Standard REST conventions are applied where `PROJECT.md` did not prescribe exact codes—such as `201 Created` on resource creation, `204 No Content` on successful deletions, `400 Bad Request` for validation/business-rule failures (BR2–BR5, BR7), `401 Unauthorized` for missing/invalid JWTs, `409 Conflict` for unique constraint collisions (duplicate email or `owner + name` company), and `503 Service Unavailable` for failing health checks.
* **Request Body & Idempotency Classifications:** The `Request Body` and `Idempotent` columns represent architectural documentation choices based on HTTP semantics (`GET`/`DELETE` as idempotent; `POST` as non-idempotent; `PATCH` marked as *Not guaranteed* depending on partial payload semantics).

---

## Example Requests and Responses


#### 1. Create a company
**Request:** `POST /api/v1/companies/`
```json
{
  "name": "apple",
  "city": "bangalore",
  "website": "www.apple.com",
  "industry": "it",
  "notes": ""
}
```

**Response:** `201 Created`
```json
{
  "id": 101,
  "name": "apple",
  "city": "bangalore",
  "website": "www.apple.com",
  "industry": "it",
  "notes": ""
}
```

---

#### 2. Create an application
**Request:** `POST /api/v1/applications/`
```json
{
  "company": 101,
  "job_title": "SDE",
  "job_link": "",
  "source": "naukri",
  "status": "applied",
  "salary_min": 10,
  "salary_max": 18,
  "applied_date": "2026-12-13"
}
```

**Response:** `201 Created`
```json
{
  "id": 102,
  "job_link": "",
  "job_title": "SDE",
  "company": 101,
  "source": "naukri",
  "status": "applied",
  "salary_min": 10,
  "salary_max": 18,
  "applied_date": "2026-12-13",
  "rounds": []
}
```

---

#### 3. Retrieve an application with nested rounds
**Request:** `GET /api/v1/applications/102/` *(No request body)*

**Response:** `200 OK`
```json
{
  "id": 102,
  "job_link": "",
  "job_title": "SDE",
  "company": 101,
  "source": "naukri",
  "status": "interview",
  "salary_min": 10,
  "salary_max": 18,
  "applied_date": "2026-12-13",
  "rounds": [
    {
      "id": 8,
      "application": 102,
      "round_type": "managerial",
      "scheduled_at": "2026-12-18T11:00:00Z",
      "result": "pending",
      "notes": ""
    }
  ]
}
```

---

#### 4. Change application status
**Request:** `POST /api/v1/applications/102/change-status/`
```json
{
  "status": "offer"
}
```

**Response:** `200 OK`
```json
{
  "id": 102,
  "job_link": "",
  "job_title": "SDE",
  "company": 101,
  "source": "naukri",
  "status": "offer",
  "salary_min": 10,
  "salary_max": 18,
  "applied_date": "2026-12-13",
  "rounds": []
}
```

---

#### 5. Validation error response
**Request:** `POST /api/v1/applications/`
```json
{
  "company": 1,
  "job_title": "",
  "source": "other",
  "status": "wishlist",
  "salary_min": null,
  "salary_max": null,
  "applied_date": null
}
```

**Response:** `400 Bad Request`
```json
{
  "detail": "Invalid input.",
  "code": "validation_error",
  "errors": {
    "job_title": [
      "This field is required."
    ]
  }
}
```
