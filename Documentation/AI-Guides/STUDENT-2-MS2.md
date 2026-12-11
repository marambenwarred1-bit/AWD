# AI Development Guide — Student 2
## MS2: Volunteer & Intervention Management

**Owner:** Student 2. **Database:** H2 (`volunteer_db`). **Package:** `com.project.volunteer`.

### Read first
Read root `PROJECT.md`, especially sections 2–11, then inspect the repository, branch and existing code.

### Mission and ownership
MS2 owns volunteer profiles, skills, availability, teams, team membership and interventions.

Initial model:
- `Volunteer`: id, firstName, lastName, email, phone, status.
- `Skill`: id, name, description.
- `Team`: id, name, specialization.
- `TeamMember`: id, volunteerId, joinedAt, role.
- `Intervention`: id, fireReportId, teamId, startDate, endDate, status.
- `VolunteerStatus`: AVAILABLE, UNAVAILABLE, ON_MISSION.
- `InterventionStatus`: PLANNED, ASSIGNED, IN_PROGRESS, COMPLETED, CANCELLED.

### REST contract
| Method | Endpoint | Success |
|---|---|---:|
| POST | `/api/volunteers` | 201 |
| GET | `/api/volunteers` | 200 |
| GET | `/api/volunteers/{id}` | 200 |
| PUT | `/api/volunteers/{id}` | 200 |
| POST | `/api/teams` | 201 |
| GET | `/api/teams/{id}` | 200 |
| POST | `/api/interventions` | 201 |
| PUT | `/api/interventions/{id}/assign` | 200 |
| PATCH | `/api/interventions/{id}/status` | 200 |

### OpenFeign
Before creating an intervention linked to a fire, call MS1 to verify `fireReportId`. Never query MS1's database. Use timeouts and a controlled error if verification is required but MS1 is unavailable.

No resource availability integration is in the corrected scope.

### RabbitMQ producer
Publish `VOLUNTEER_ASSIGNED` after assignment persistence and `INTERVENTION_COMPLETED` after the completion transition persists. Use the shared event envelope in `PROJECT.md`. MS2 does not send notifications.

### Explicit exclusions
Do not implement fire-report persistence, forest/risk data, notification delivery, equipment/vehicles/stock/maintenance, or MS4. Store external IDs as scalar values; no cross-service JPA relationships.

### Suggested package layout
```text
com.project.volunteer/
├── controller/
├── service/
├── repository/
├── entity/
├── dto/
├── mapper/
├── client/
├── event/dto/
├── event/publisher/
├── config/
└── exception/
```

### Implementation order
1. Confirm versions and inspect repository.
2. Generate/verify Spring Boot Maven project.
3. Configure H2.
4. Implement entities, repositories and validation.
5. Implement volunteer, skills and availability rules.
6. Implement teams and membership.
7. Implement intervention lifecycle and assignment.
8. Implement MS1 Feign client and controlled failures.
9. Implement REST controllers and API docs.
10. Publish agreed events after persistence.
11. Add unit/integration tests and run Maven verification.

### Required tests
Volunteer validation, skills/team membership, availability rules, rejecting unverified fire reports, MS1 success/not-found/timeout/unavailable, intervention transitions, event publication after persistence and event schema.

### Prompt for the coding assistant
You are assisting Student 2 on MS2 only. Read root `PROJECT.md` and this guide. Inspect the repository and work only in `Backend/ms2-volunteer-intervention/` unless explicitly authorized. MS2 owns volunteers, skills, availability, teams, membership and interventions. Use H2, DTOs, validation, layered architecture and tests. Verify `fireReportId` through MS1's documented OpenFeign API; never query another database. Publish assignment/completion events after persistence; never send notifications directly. Do not implement equipment/resource features or create MS4. Do not modify MS1, MS3 or MS5 without team approval. Report changed files, endpoints/events, actual test results, run commands and unresolved decisions. Never claim unrun tests passed.
