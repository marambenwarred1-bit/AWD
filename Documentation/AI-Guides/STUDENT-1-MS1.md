# AI Development Guide — Student 1
## MS1: Fire Reporting & Monitoring

**Owner:** Student 1. **Database:** H2 (`fire_db`). **Package:** `com.project.fire`.

### Read first
Read root `PROJECT.md`, especially sections 2–11, and the Mermaid diagrams. Inspect the existing repository, branch and dependencies before editing.

### Mission and ownership
MS1 owns fire reports, fire locations, image metadata, report status transitions and status history.

Initial model:
- `FireReport`: id, title, description, reportedAt, status, reporterId.
- `FireLocation`: id, latitude, longitude, address.
- `FireImage`: id, imageUrl, uploadedAt.
- `FireStatusHistory`: id, oldStatus, newStatus, changedAt, changedBy.
- `FireStatus`: REPORTED, VERIFIED, IN_PROGRESS, CONTROLLED, CLOSED.

### REST contract
| Method | Endpoint | Success |
|---|---|---:|
| POST | `/api/fires` | 201 |
| GET | `/api/fires` | 200 |
| GET | `/api/fires/{id}` | 200 |
| PUT | `/api/fires/{id}` | 200 |
| PATCH | `/api/fires/{id}/status` | 200 |
| GET | `/api/fires/{id}/history` | 200 |

### OpenFeign
MS1 calls MS3 to retrieve forest-zone context when required. Use the agreed internal endpoint and DTO. Never access MS3's database. Configure timeouts and controlled failure responses.

### RabbitMQ producer
Publish `FIRE_REPORTED` after report persistence and `FIRE_STATUS_CHANGED` after a valid persisted status transition. Use the common event envelope from `PROJECT.md`. MS1 publishes; MS5 handles delivery.

### Explicit exclusions
Do not implement volunteer/team/intervention persistence, forest/risk persistence, notification delivery, equipment/resource management, or MS4. Never create JPA relationships to entities owned by another service.

### Suggested package layout
```text
com.project.fire/
├── controller/
├── service/
├── repository/
├── entity/
├── dto/request/
├── dto/response/
├── mapper/
├── client/
├── event/dto/
├── event/publisher/
├── config/
└── exception/
```

### Implementation order
1. Confirm Java/Spring versions and inspect the module.
2. Generate/verify Spring Boot Maven project.
3. Configure H2.
4. Implement entities, repositories and schema strategy.
5. Implement DTOs, validation, mappers and exceptions.
6. Implement business rules and status transitions.
7. Implement REST controllers and OpenAPI documentation.
8. Implement MS3 Feign client and failure handling.
9. Implement event publication.
10. Add unit, repository, controller, Feign and event tests.
11. Run Maven tests/package and report actual results.

### Required tests
Creation validation, coordinate validation, not-found, invalid status transitions, history creation, MS3 success/timeout/unavailable, publication only after persistence, event schema and unique eventId.

### Prompt for the coding assistant
You are assisting Student 1 on MS1 only. Read root `PROJECT.md` and this guide first. Inspect the repository. Work only in `Backend/ms1-fire-reporting/` unless explicitly authorized. Preserve ownership: MS1 owns reports, locations, image metadata and status history. Use H2, DTOs, validation, layered architecture and tests. Call MS3 only through its documented OpenFeign API. Publish fire events after successful persistence; never implement notification delivery. Do not create MS4. Do not modify MS2, MS3 or MS5 without team approval. At completion, list changed files, endpoints/events, tests actually run, run instructions and unresolved decisions. Never claim unrun tests passed.
