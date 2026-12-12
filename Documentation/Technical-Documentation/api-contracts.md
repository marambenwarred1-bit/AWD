# Index des contrats API et événements

> **Version :** 2.0 — Architecture à 5 microservices (MS1, MS2, MS3, MS4, MS5-AI)  
> **MS5 :** Python / FastAPI avec pipeline IA

---

## Appels synchrones (REST / OpenFeign)

| Source | Cible | Endpoint interne | Description |
|---|---|---|---|
| MS1 → MS3 | `GET /internal/zones/{zoneId}` | Consulter le contexte d'une zone forestière |
| MS2 → MS1 | `GET /internal/fires/{fireReportId}/existence` | Vérifier l'existence d'un signalement |
| MS4 → MS2 | `GET /internal/interventions/{id}` | Vérifier une intervention avant affectation de ressource |
| MS2 → MS4 | `GET /internal/resources/available` | Consulter les ressources disponibles pour une intervention |

---

## API REST publiques (via API Gateway)

### MS1 — Fire Reporting & Monitoring

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| POST | `/api/fires` | Créer un signalement | 201, 400, 401, 403 |
| GET | `/api/fires` | Lister/filtrer les signalements | 200, 401, 403 |
| GET | `/api/fires/{id}` | Détail d'un signalement | 200, 404 |
| PUT | `/api/fires/{id}` | Modifier les champs autorisés | 200, 400, 404 |
| PATCH | `/api/fires/{id}/status` | Modifier le statut | 200, 400, 403, 404 |
| POST | `/api/fires/{id}/images` | Ajouter une image | 201, 400, 404 |
| GET | `/api/fires/{id}/history` | Historique du statut | 200, 404 |

### MS2 — Volunteer & Intervention Management

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| POST | `/api/volunteers` | Inscrire un volontaire | 201, 400, 409 |
| GET | `/api/volunteers` | Rechercher des volontaires | 200 |
| GET | `/api/volunteers/{id}` | Détail d'un volontaire | 200, 404 |
| PUT | `/api/volunteers/{id}` | Modifier le profil | 200, 400, 404 |
| PATCH | `/api/volunteers/{id}/availability` | Modifier disponibilité | 200, 400, 404 |
| POST | `/api/teams` | Créer une équipe | 201, 400 |
| GET | `/api/teams` | Lister les équipes | 200 |
| GET | `/api/teams/{id}` | Consulter une équipe | 200, 404 |
| POST | `/api/teams/{id}/members` | Ajouter un membre | 201, 404, 409 |
| POST | `/api/interventions` | Créer une intervention | 201, 400, 404 |
| POST | `/api/interventions/{id}/assign` | Affecter une équipe | 200, 404, 409 |
| PATCH | `/api/interventions/{id}/status` | Modifier le statut | 200, 400, 404 |

### MS3 — Forest Management & Risk Assessment

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| POST | `/api/forests` | Créer une forêt | 201, 400 |
| GET | `/api/forests` | Lister les forêts | 200 |
| GET | `/api/forests/{id}` | Détail d'une forêt | 200, 404 |
| PUT | `/api/forests/{id}` | Modifier une forêt | 200, 404 |
| POST | `/api/forests/{id}/zones` | Créer une zone | 201, 404 |
| GET | `/api/zones/{id}` | Détail d'une zone | 200, 404 |
| POST | `/api/zones/{id}/vegetation` | Ajouter des données végétation | 201, 404 |
| POST | `/api/zones/{id}/environmental-data` | Ajouter des mesures | 201, 400, 404 |
| POST | `/api/zones/{id}/risk-assessments` | Calculer une évaluation | 201, 400, 404 |
| GET | `/api/zones/{id}/risk-assessments` | Historique des risques | 200, 404 |

### MS4 — Equipment & Resource Management

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| POST | `/api/equipment` | Enregistrer un équipement | 201, 400 |
| GET | `/api/equipment` | Lister les équipements | 200 |
| GET | `/api/equipment/{id}` | Détail d'un équipement | 200, 404 |
| PUT | `/api/equipment/{id}` | Modifier un équipement | 200, 400, 404 |
| PATCH | `/api/equipment/{id}/status` | Changer le statut | 200, 400, 404 |
| POST | `/api/vehicles` | Enregistrer un véhicule | 201, 400 |
| GET | `/api/vehicles` | Lister les véhicules | 200 |
| GET | `/api/vehicles/{id}` | Détail d'un véhicule | 200, 404 |
| PUT | `/api/vehicles/{id}` | Modifier un véhicule | 200, 400, 404 |
| PATCH | `/api/vehicles/{id}/status` | Changer le statut | 200, 400, 404 |
| POST | `/api/resource-assignments` | Affecter une ressource | 201, 400, 404, 409 |
| GET | `/api/resource-assignments` | Lister les affectations | 200 |
| PATCH | `/api/resource-assignments/{id}/status` | Modifier le statut | 200, 400, 404 |
| POST | `/api/maintenance-records` | Créer un enregistrement maintenance | 201, 400, 404 |
| GET | `/api/maintenance-records` | Lister l'historique maintenance | 200 |
| GET | `/api/equipment/{id}/maintenance` | Historique maintenance d'un équipement | 200, 404 |

### MS5 — AI-Powered Notification (Python/FastAPI)

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| GET | `/api/notifications` | Lister les notifications | 200, 401, 403 |
| GET | `/api/notifications/{id}` | Détail d'une notification | 200, 404 |
| GET | `/api/notifications/history` | Historique de livraison | 200, 401, 403 |
| GET | `/api/notifications/analytics` | Statistiques IA (priorités, anomalies) | 200, 401, 403 |
| POST | `/api/notifications/test` | Test d'envoi (protégé) | 202, 401, 403 |

---

## Événements asynchrones (RabbitMQ)

| Événement | Producteur | Routing Key | Queue | Description |
|---|---|---|---|---|
| `FIRE_REPORTED` | MS1 | `fire.reported` | `notification.fire` | Nouveau signalement |
| `FIRE_STATUS_CHANGED` | MS1 | `fire.status.changed` | `notification.fire` | Changement de statut |
| `VOLUNTEER_ASSIGNED` | MS2 | `volunteer.assigned` | `notification.volunteer` | Affectation volontaire |
| `INTERVENTION_COMPLETED` | MS2 | `intervention.completed` | `notification.volunteer` | Clôture intervention |
| `HIGH_RISK_DETECTED` | MS3 | `risk.high` | `notification.risk` | Seuil de risque atteint |
| `RESOURCE_ASSIGNED` | MS4 | `resource.assigned` | `notification.equipment` | Ressource affectée |
| `MAINTENANCE_OVERDUE` | MS4 | `maintenance.overdue` | `notification.equipment` | Maintenance en retard |

**Exchange :** `forest.events` (type `topic`)  
**Dead Letter Exchange :** `forest.events.dlx`

---

## Pipeline IA dans MS5

Chaque événement consommé traverse le pipeline suivant :

1. **Idempotency check** — vérifier si `eventId` a déjà été traité
2. **AI Priority Scoring** — classifier l'urgence (LOW / MEDIUM / HIGH / CRITICAL) via Random Forest
3. **NLP Summarization** — générer un message lisible via templates ou Transformers (BART)
4. **Anomaly Detection** — détecter les patterns inhabituels via Isolation Forest
5. **Notification dispatch** — créer et envoyer la notification (Email / SMS)
6. **Delivery tracking** — enregistrer le résultat et l'historique

---

## Enveloppe commune des événements

```json
{
  "eventId": "uuid",
  "eventType": "EVENT_TYPE",
  "eventVersion": 1,
  "occurredAt": "2026-12-12T09:30:00Z",
  "producer": "ms-name",
  "aggregateId": "resource-id",
  "correlationId": "request-or-workflow-id",
  "payload": { }
}
```

Tout changement de contrat nécessite revue par les services concernés.
