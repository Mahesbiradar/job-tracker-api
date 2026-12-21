# PROJECT_STATE.md
Last updated: 2026-12-14 after session S02

## Progress
- Sessions completed: S01, S02
- Current milestone: M1 Foundation

## Environment
- Python version: <fill>
- Database: PostgreSQL <version>
- Repo URL: <fill>
- Deployed URL: not yet

## What exists in the code
- Apps: none yet
- Models: none yet (planned in PROJECT.md section 1.6)
- Endpoints done: none
- Business rules enforced: none
- Tests: none, CI: not set up

## Documentation
- README.md: initial skeleton created and committed
- docs/api-design.md: REST API design contract completed in S02; includes endpoints, examples, error format, versioning, pagination, throttling and HATEOAS awareness
- S01 learning notes: maintained separately, outside the repository
- notes/S02-rest-api-design-principles.md: prepared during S02 Phase 4; commit status pending user confirmation

## Decisions made (copy from docs/decisions.md)
- API versioning: URL Path Versioning using `/api/v1/`
- Pagination: page-number for applications and companies; cursor for status history
- Pagination limits: 20 default, 100 maximum
- Throttling: login 5/min, anonymous 20/min, authenticated 200/min
- HATEOAS: awareness only; no fully hypermedia-driven implementation

## Known issues / TODO
- Commit S02 documentation and notes if not already committed
- Set up Django project and apps in S03
- Add health endpoint in S03
- Draw Django request lifecycle in docs/

## Weak topics (from reviews)
- Explain the Django request lifecycle in precise technical sequence
- Distinguish authentication from authorization terminology
- Distinguish a generally valid REST design from the exact project API contract
