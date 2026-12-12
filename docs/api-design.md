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
| 3. Companies | `PATCH` | `/api/v1/companies/{id}/` | Update specific company | Yes | `200` | `400`, `401`, `404` | Yes | Not guaranteed |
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

---

## Project Requirements vs. Proposed Error-Handling Decisions

### Explicit Project Requirements (`PROJECT.md`)
* **Endpoint Paths, Methods & Auth:** All 26 routes, HTTP methods, purposes, and authentication flags are strictly defined in Section 1.8 of `PROJECT.md`.
* **Ownership Isolation (`404`):** Per Business Rule **BR1**, accessing or modifying another user's record returns `404 Not Found` (rather than `403 Forbidden`) to prevent resource enumeration.
* **Company Deletion Conflict (`409`):** Per Business Rule **BR6**, attempting to delete a company that has linked applications explicitly requires a `409 Conflict` response.
* **Standardized Error Payload:** Every error response must return the JSON envelope `{ "detail": "...", "code": "...", "errors": {...} }`.

### Proposed Design & Error-Handling Decisions
* **HTTP Status Codes (`200`, `201`, `204`, `400`, `401`, `500`, `503`):** Standard REST conventions are applied where `PROJECT.md` did not prescribe exact codes—such as `201 Created` on resource creation, `204 No Content` on successful deletions, `400 Bad Request` for validation/business-rule failures (BR2–BR5, BR7), `401 Unauthorized` for missing/invalid JWTs, `409 Conflict` for unique constraint collisions (duplicate email or `owner + name` company), and `503 Service Unavailable` for failing health checks.
* **Request Body & Idempotency Classifications:** The `Request Body` and `Idempotent` columns represent architectural documentation choices based on HTTP semantics (`GET`/`DELETE` as idempotent; `POST` as non-idempotent; `PATCH` marked as *Not guaranteed* depending on partial payload semantics).
