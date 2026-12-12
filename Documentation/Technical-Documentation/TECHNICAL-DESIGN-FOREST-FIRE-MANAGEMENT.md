# Forest Fire Management System
## Document technique de conception — Version 3.0

**Version :** 3.0  
**Périmètre :** MS1, MS2, MS3 (IA groupe), MS4 et MS5  
**Architecture :** Polyglotte — Java/Spring Boot (MS1, MS2, MS4, MS5) + Python/FastAPI (MS3)  
**Config Server :** Retiré de l'architecture

---

# 1. Présentation

## 1.1 Description

**Forest Fire Management System** est une application web distribuée organisée en **5 microservices** avec une architecture **polyglotte** :

| Service | Stack | Responsable |
|---|---|---|
| MS1 — Fire Reporting & Monitoring | Java / Spring Boot / H2 | Étudiant 1 (individuel) |
| MS2 — Volunteer & Intervention Management | Java / Spring Boot / H2 | Étudiant 2 (individuel) |
| **MS3 — AI Forest Management & Risk Assessment** | **Python / FastAPI / MongoDB** | **Groupe (4 étudiants)** |
| MS4 — Equipment & Resource Management | Java / Spring Boot / PostgreSQL | Étudiant 4 (individuel) |
| MS5 — Notification, Alert & Mission Dispatch | Java / Spring Boot / H2 | Étudiant 3 (individuel) |

**Infrastructure :** API Gateway (Spring Cloud), Eureka (Discovery), Keycloak (Auth/JWT), RabbitMQ (Events), Docker Compose.

## 1.2 Objectifs

1. Signalements géolocalisés d'incendies.
2. Gestion des volontaires, équipes et interventions.
3. **Prédiction IA du risque d'incendie** (ML + FWI + anomaly detection).
4. Gestion des équipements, véhicules et maintenance.
5. Alertes, notifications et dispatch d'ordres de mission.
6. Architecture polyglotte démontrant l'interopérabilité Java/Python.

---

# 2. Découpage en microservices

## 2.1 Principe

Chaque service possède : son modèle métier, sa base de données, ses API, ses événements. Aucun accès direct aux bases d'un autre service.

## 2.2 MS3 — AI Forest Management & Risk Assessment (GROUPE, PYTHON)

**Mission :** Gérer les forêts, zones et végétation. Prédire le risque d'incendie via un pipeline IA.

**Stack :** Python 3.11+ / FastAPI / MongoDB / scikit-learn

**Pipeline IA :**
1. **ML Risk Prediction** (scikit-learn Random Forest) — prédit le score de risque à partir de : température, humidité, vent, type et densité de végétation, précipitations.
2. **Fire Weather Index** — calcul FWI inspiré du système canadien (FFMC, DMC, ISI, BUI, FWI).
3. **Environmental Anomaly Detection** (Isolation Forest) — détecte les patterns inhabituels.

**Formule algorithmique documentée (fallback) :**
```
riskScore = (tempFactor × 0.30) + (humidityFactor × 0.25)
          + (windFactor × 0.20) + (vegetationFactor × 0.15)
          + (rainfallFactor × 0.10)
```
Chaque facteur est normalisé à 0-100 avant pondération. Seuils : LOW < 40, MEDIUM < 70, HIGH < 85, CRITICAL ≥ 85.

## 2.3 MS5 — Notification, Alert & Mission Dispatch (INDIVIDUEL, JAVA)

**Mission :** Consommer les événements métier, créer des alertes, envoyer des notifications et dispatcher les ordres de mission aux équipes.

**Stack :** Java / Spring Boot / H2

**Entités :** Alert, Notification, NotificationRecipient, NotificationHistory.

**Fonctionnement :**
- Consomme les 7 types d'événements via Spring AMQP.
- Crée une alerte pour chaque événement.
- Détermine les destinataires et la priorité selon des règles métier.
- Envoie les notifications par email/SMS.
- Idempotence par `eventId`.

---

# 3. Données par service

| Service | Base | Moteur | Tables/collections principales |
|---|---|---|---|
| MS1 | `fire_db` | H2 | `fire_reports`, `fire_locations`, `fire_images`, `fire_status_history` |
| MS2 | `volunteer_db` | H2 | `volunteers`, `skills`, `volunteer_skills`, `teams`, `team_members`, `interventions` |
| MS3 | `forest_db` | MongoDB | `forests`, `forest_zones`, `vegetation`, `environmental_data`, `risk_assessments` |
| MS4 | `equipment_db` | PostgreSQL | `equipment`, `vehicles`, `resource_assignments`, `maintenance_records` |
| MS5 | `notification_db` | H2 | `alerts`, `notifications`, `notification_recipients`, `notification_history` |

---

# 4. Communications

## 4.1 Synchrones (REST / OpenFeign)

| Source → Cible | Description |
|---|---|
| MS1 → MS3 | Consulter le contexte d'une zone forestière |
| MS2 → MS1 | Vérifier l'existence d'un signalement |
| MS4 → MS2 | Vérifier une intervention |
| MS2 → MS4 | Consulter les ressources disponibles |

## 4.2 Asynchrones (RabbitMQ)

| Événement | Producteur | Routing Key | Queue |
|---|---|---|---|
| `FIRE_REPORTED` | MS1 | `fire.reported` | `notification.fire` |
| `FIRE_STATUS_CHANGED` | MS1 | `fire.status.changed` | `notification.fire` |
| `VOLUNTEER_ASSIGNED` | MS2 | `volunteer.assigned` | `notification.volunteer` |
| `INTERVENTION_COMPLETED` | MS2 | `intervention.completed` | `notification.volunteer` |
| `HIGH_RISK_DETECTED` | MS3 (Python) | `risk.high` | `notification.risk` |
| `RESOURCE_ASSIGNED` | MS4 | `resource.assigned` | `notification.equipment` |
| `MAINTENANCE_OVERDUE` | MS4 | `maintenance.overdue` | `notification.equipment` |

**Note :** MS3 publie depuis Python (aio-pika). MS5 consomme en Java (Spring AMQP). Le format JSON commun assure l'interopérabilité.

---

# 5. Infrastructure

| Composant | Technologie |
|---|---|
| API Gateway | Spring Cloud Gateway |
| Discovery | Eureka |
| Auth | Keycloak + JWT |
| Messaging | RabbitMQ |
| Containers | Docker Compose |

**Config Server : retiré.** La configuration est gérée par `application.yml` et variables d'environnement.

## 5.1 Docker Compose

Services : RabbitMQ, Keycloak, MongoDB (MS3), PostgreSQL (MS4). MS1/MS2/MS5 utilisent H2 embarqué.

---

# 6. Technologies

| Technologie | Utilisation |
|---|---|
| Angular | Frontend |
| Java / Spring Boot | MS1, MS2, MS4, MS5 |
| **Python / FastAPI** | **MS3 (IA)** |
| Spring Cloud Gateway | API Gateway |
| Eureka | Service Discovery |
| OpenFeign | Appels REST inter-services (Java) |
| RabbitMQ | Messagerie asynchrone |
| Keycloak + JWT | Authentification |
| H2 | MS1, MS2, MS5 |
| **PostgreSQL** | **MS4** |
| **MongoDB** | **MS3** |
| **scikit-learn** | **ML : Risk Prediction, Anomaly Detection** |
| Docker Compose | Environnement |

---

# 7. Répartition

| Étudiant | Service individuel | Contribution MS3 (groupe IA) |
|---|---|---|
| Étudiant 1 | MS1 — Fire Reporting | Intégration REST MS1↔MS3 + publication événements |
| Étudiant 2 | MS2 — Volunteer & Intervention | Topologie RabbitMQ + tests inter-services |
| Étudiant 3 | MS5 — Alert & Mission Dispatch | Modèle MongoDB + API REST de MS3 |
| Étudiant 4 | MS4 — Equipment & Resource | Pipeline IA (Risk Predictor + FWI + Anomaly) |

---

# 8. Rôles Keycloak

| Rôle | Accès |
|---|---|
| `CITIZEN` | Signalements personnels |
| `VOLUNTEER` | Profil et affectations |
| `COORDINATOR` | Signalements, équipes, interventions, ressources, alertes |
| `FOREST_MANAGER` | Forêts, zones, évaluations IA |
| `LOGISTICS_MANAGER` | Équipements, véhicules, maintenance |
| `ADMIN` | Administration transversale |

---

# 9. Scénario de validation

1. Citoyen signale un incendie → MS1 → `FIRE_REPORTED` → MS5 → alerte coordinateur.
2. Responsable forestier lance évaluation IA → MS3 → pipeline ML + FWI + Anomaly → `HIGH_RISK_DETECTED` → MS5 → alerte CRITICAL.
3. Coordinateur crée intervention → MS2 → vérifie signalement via MS1 → `VOLUNTEER_ASSIGNED` → MS5 → dispatch mission.
4. Coordinateur affecte ressources → MS4 → vérifie intervention via MS2 → `RESOURCE_ASSIGNED` → MS5 → notification.
5. Intervention se déroule → clôture → `INTERVENTION_COMPLETED` → MS5 → notifications finales.
6. Maintenance détectée en retard → MS4 → `MAINTENANCE_OVERDUE` → MS5 → alerte logisticien.

**Périmètre final : MS1 + MS2 + MS3 (IA groupe, Python) + MS4 + MS5 (simple, Java).**
