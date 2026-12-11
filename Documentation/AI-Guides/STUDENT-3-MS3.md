# AI Development Guide — Student 3
## MS3: Forest Management & Risk Assessment

**Owner:** Student 3. **Database:** H2 (`forest_db`). **Package:** `com.project.forest`.

### Read first
Read root `PROJECT.md`, especially sections 2–11 and 15, then inspect the repository and current implementation.

### Mission and ownership
MS3 owns forests, forest zones, vegetation, environmental observations and risk assessments.

Initial model:
- `Forest`: id, name, region, area, forestType.
- `ForestZone`: id, name, latitude, longitude, area, riskCategory.
- `Vegetation`: id, type, density, description.
- `EnvironmentalData`: id, temperature, humidity, windSpeed, recordedAt.
- `RiskAssessment`: id, riskScore, riskLevel, assessedAt.
- `RiskLevel`: LOW, MEDIUM, HIGH, CRITICAL.

### REST contract
| Method | Endpoint | Success |
|---|---|---:|
| POST | `/api/forests` | 201 |
| GET | `/api/forests` | 200 |
| GET | `/api/forests/{id}` | 200 |
| POST | `/api/zones` | 201 |
| GET | `/api/zones/{id}` | 200 |
| POST | `/api/environmental-data` | 201 |
| POST | `/api/risk-assessments` | 201 |
| GET | `/api/zones/{id}/risk` | 200 |

### OpenFeign boundary
Expose a stable internal endpoint for MS1, proposed as `GET /internal/zones/{zoneId}`. Return only required zone information. Coordinate DTO changes with Student 1. Never expose repositories or database access.

### Risk calculation
Implement in a dedicated service. Document input variables and units, valid ranges, normalization, weights/formula, score range, thresholds and behavior for missing/stale observations. Treat it as an educational model unless an authoritative validated method and data source are adopted. Do not claim live sensor/weather data if it is manually entered or simulated.

### RabbitMQ producer
Publish `HIGH_RISK_DETECTED` only after a HIGH/CRITICAL assessment is persisted. Include forestZoneId, riskScore, riskLevel and common event metadata. MS5 handles notification delivery.

### Explicit exclusions
Do not implement fire-report persistence, volunteer/team/intervention persistence, notification delivery, equipment/resources or MS4.

### Suggested package layout
```text
com.project.forest/
├── controller/
├── service/
├── repository/
├── entity/
├── dto/
├── mapper/
├── event/dto/
├── event/publisher/
├── config/
└── exception/
```

### Implementation order
1. Confirm versions and inspect repository.
2. Generate/verify Spring Boot Maven project.
3. Configure H2.
4. Implement forest and zone persistence.
5. Implement vegetation and observations.
6. Agree and document risk formula/thresholds.
7. Implement risk calculation and history.
8. Expose internal zone endpoint for MS1.
9. Publish high-risk event after persistence.
10. Add validation, API docs and tests.
11. Run Maven verification and document results.

### Required tests
Forest/zone validation, coordinate/area ranges, environmental data ranges, deterministic risk calculation, all thresholds and boundary values, missing/stale observations, internal endpoint success/not-found, event publication only after persistence and payload contract.

### Prompt for the coding assistant
You are assisting Student 3 on MS3 only. Read root `PROJECT.md` and this guide. Inspect the repository first, then work only in `Backend/ms3-forest-risk/` unless explicitly authorized. MS3 owns forests, zones, vegetation, environmental observations and risk assessments. Use H2, DTOs, validation, layered architecture and tests. Expose zone information to MS1 through the agreed internal REST/Feign contract. Implement a transparent, documented educational risk formula; do not claim scientific validation or live sensor integration without evidence. Publish HIGH_RISK_DETECTED after persistence; never implement notification delivery. Do not create MS4. Do not modify MS1, MS2 or MS5 without team approval. Report files changed, endpoints/events, tests actually run, run instructions and unresolved decisions.
