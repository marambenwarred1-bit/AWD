# Index des contrats API et événements

> **Version :** 3.0 — Architecture à 5 microservices  
> **MS3 (groupe) :** Python / FastAPI avec pipeline IA (prédiction de risque)  
> **MS5 (individuel) :** Java / Spring Boot — alertes, notifications et dispatch de missions  
> **Config Server :** retiré de l'architecture

---

## Appels synchrones (REST / OpenFeign)

| Source → Cible | Endpoint interne | Description |
|---|---|---|
| MS1 → MS3 | `GET /api/zones/{zoneId}` | Consulter le contexte d'une zone forestière |
| MS2 → MS1 | `GET /internal/fires/{fireReportId}/existence` | Vérifier l'existence d'un signalement |
| MS4 → MS2 | `GET /internal/interventions/{id}` | Vérifier une intervention |
| MS2 → MS4 | `GET /internal/resources/available` | Consulter les ressources disponibles |

---

## API REST publiques (via API Gateway)

### MS1 — Fire Reporting & Monitoring *(Java / Spring Boot / H2)*

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| POST | `/api/fires` | Créer un signalement | 201, 400, 401, 403 |
| GET | `/api/fires` | Lister/filtrer les signalements | 200, 401, 403 |
| GET | `/api/fires/{id}` | Détail d'un signalement | 200, 404 |
| PUT | `/api/fires/{id}` | Modifier les champs autorisés | 200, 400, 404 |
| PATCH | `/api/fires/{id}/status` | Modifier le statut | 200, 400, 403, 404 |
| POST | `/api/fires/{id}/images` | Ajouter une image | 201, 400, 404 |
| GET | `/api/fires/{id}/history` | Historique du statut | 200, 404 |

### MS2 — Volunteer & Intervention Management *(Java / Spring Boot / H2)*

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

### MS3 — AI Forest Management & Risk Assessment *(Python / FastAPI / MongoDB)*

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| POST | `/api/forests` | Créer une forêt | 201, 400 |
| GET | `/api/forests` | Lister les forêts | 200 |
| GET | `/api/forests/{id}` | Détail d'une forêt | 200, 404 |
| PUT | `/api/forests/{id}` | Modifier une forêt | 200, 404 |
| POST | `/api/forests/{id}/zones` | Créer une zone | 201, 404 |
| GET | `/api/zones/{id}` | Détail d'une zone | 200, 404 |
| POST | `/api/zones/{id}/vegetation` | Ajouter végétation | 201, 404 |
| POST | `/api/environmental-data` | Enregistrer des mesures **(+ analyse IA)** | 201, 400, 404 |
| POST | `/api/risk-assessments/zones/{id}` | **Calculer le risque (pipeline IA)** | 201, 400, 404 |
| GET | `/api/risk-assessments/zones/{id}` | Historique des évaluations | 200, 404 |
| GET | `/api/environmental-data/zones/{id}/stats` | **Statistiques IA environnementales** | 200, 404 |

### MS4 — Equipment & Resource Management *(Java / Spring Boot / PostgreSQL)*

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
| POST | `/api/resource-assignments` | Affecter une ressource | 201, 400, 404, 409 |
| PATCH | `/api/resource-assignments/{id}/status` | Modifier statut affectation | 200, 400, 404 |
| POST | `/api/maintenance-records` | Créer un enregistrement maintenance | 201, 400, 404 |
| GET | `/api/equipment/{id}/maintenance` | Historique maintenance | 200, 404 |

### MS5 — Notification, Alert & Mission Dispatch *(Java / Spring Boot / H2)*

| Méthode | Endpoint | Description | Réponses |
|---|---|---|---|
| GET | `/api/notifications` | Lister les notifications | 200, 401, 403 |
| GET | `/api/notifications/{id}` | Détail d'une notification | 200, 404 |
| GET | `/api/notifications/history` | Historique de livraison | 200, 401, 403 |
| GET | `/api/alerts` | Lister les alertes | 200, 401, 403 |
| GET | `/api/alerts/{id}` | Détail d'une alerte | 200, 404 |
| PATCH | `/api/alerts/{id}/acknowledge` | Acquitter une alerte | 200, 404 |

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

## Pipeline IA dans MS3 (et non MS5)

Chaque évaluation de risque traverse le pipeline :

1. **Retrieve data** — dernières données environnementales + végétation
2. **ML Risk Prediction** — prédiction du score de risque (scikit-learn Random Forest)
3. **Fire Weather Index** — calcul FWI (inspiré système canadien)
4. **Environmental Anomaly Analysis** — détection de patterns inhabituels (Isolation Forest)
5. **Persist assessment** — enregistrer dans MongoDB
6. **Publish event** — `HIGH_RISK_DETECTED` si score ≥ seuil

Tout changement de contrat nécessite revue par les services concernés.
