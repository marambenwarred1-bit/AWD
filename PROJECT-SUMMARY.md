# 🌲 Forest Fire Management System — Project Summary

> **Version :** 2.0 | **Date :** Décembre 2026  
> **Architecture :** 5 microservices polyglotte | **Équipe :** 4 étudiants  
> **Stack :** Java/Spring Boot + Python/FastAPI + Angular  

Ce document résume l'ensemble de l'architecture, de la conception et de l'organisation du projet Forest Fire Management System.

---

## 📋 Table des matières

1. [Vision du projet](#1-vision-du-projet)
2. [Architecture polyglotte](#2-architecture-polyglotte)
3. [Les 5 microservices](#3-les-5-microservices)
4. [Modèles de données](#4-modèles-de-données)
5. [Communications inter-services](#5-communications-inter-services)
6. [Pipeline IA de MS5](#6-pipeline-ia-de-ms5)
7. [API REST — Contrats](#7-api-rest--contrats)
8. [Infrastructure & DevOps](#8-infrastructure--devops)
9. [Frontend Angular](#9-frontend-angular)
10. [Sécurité](#10-sécurité)
11. [Répartition de l'équipe](#11-répartition-de-léquipe)
12. [Structure du dépôt](#12-structure-du-dépôt)
13. [Scénario end-to-end](#13-scénario-end-to-end)
14. [Diagrammes de référence](#14-diagrammes-de-référence)

---

## 1. Vision du projet

**Forest Fire Management System** est une plateforme web distribuée de gestion et de prévention des incendies de forêt. Elle permet de :

- **Signaler** les incendies en temps réel avec géolocalisation et photos
- **Coordonner** les volontaires et organiser les interventions sur le terrain
- **Gérer** les équipements et véhicules d'intervention, et piloter leur maintenance
- **Surveiller** les zones forestières et évaluer les risques d'incendie
- **Notifier** les acteurs concernés avec un système de **notifications IA** (scoring de priorité, résumé NLP, détection d'anomalies)

### Acteurs

| Acteur | Rôle |
|---|---|
| 👤 Citoyen / Reporter | Signale les incendies, suit ses alertes |
| 👨‍🚒 Volontaire | Gère son profil, compétences, disponibilité et missions |
| 👨‍💼 Coordinateur / Admin | Pilote signalements, équipes, interventions et ressources |
| 🌲 Responsable forestier | Gère forêts, zones, végétation et évaluations de risque |
| 🔧 Responsable logistique | Gère équipements, véhicules, affectations et maintenance |

---

## 2. Architecture polyglotte

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        DOCKER HOST                                      │
│                                                                         │
│  ┌──────────┐  ┌────────────┐  ┌────────┐  ┌──────────────────────────┐│
│  │ Keycloak │  │ API Gateway│  │ Eureka │  │     Config Server        ││
│  │ (Auth)   │  │ (Routing)  │  │(Disco) │  │  (Centralized Config)   ││
│  └──────────┘  └─────┬──────┘  └────────┘  └──────────────────────────┘│
│                       │                                                 │
│  ┌────────────────────┼─────────────────────────────────────────┐      │
│  │                MICROSERVICES                                  │      │
│  │                                                               │      │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐│      │
│  │  │   MS1    │ │   MS2    │ │   MS3    │ │      MS4         ││      │
│  │  │  Fire    │ │Volunteer │ │ Forest   │ │   Equipment      ││      │
│  │  │Reporting │ │Intervent.│ │  & Risk  │ │   & Resource     ││      │
│  │  │          │ │          │ │          │ │                   ││      │
│  │  │Java/     │ │Java/     │ │Java/     │ │Java/             ││      │
│  │  │Spring    │ │Spring    │ │Spring    │ │Spring Boot       ││      │
│  │  │Boot      │ │Boot      │ │Boot      │ │                   ││      │
│  │  │  ┌──┐   │ │  ┌──┐   │ │  ┌──┐   │ │  ┌────────────┐  ││      │
│  │  │  │H2│   │ │  │H2│   │ │  │H2│   │ │  │ PostgreSQL │  ││      │
│  │  │  └──┘   │ │  └──┘   │ │  └──┘   │ │  └────────────┘  ││      │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘│      │
│  │                                                               │      │
│  │  ┌───────────────────────────────────────────────────────────┐│      │
│  │  │                    MS5 — AI Notification                   ││      │
│  │  │                 Python / FastAPI / MongoDB                  ││      │
│  │  │                                                             ││      │
│  │  │  ┌─────────────┐ ┌───────────────┐ ┌───────────────────┐  ││      │
│  │  │  │  Priority    │ │ NLP Event     │ │ Anomaly           │  ││      │
│  │  │  │  Scorer      │ │ Summarizer    │ │ Detector          │  ││      │
│  │  │  │ (scikit-     │ │ (Transformers)│ │ (Isolation Forest)│  ││      │
│  │  │  │  learn)      │ │               │ │                   │  ││      │
│  │  │  └─────────────┘ └───────────────┘ └───────────────────┘  ││      │
│  │  │                 ┌─────────┐                                 ││      │
│  │  │                 │ MongoDB │                                 ││      │
│  │  │                 └─────────┘                                 ││      │
│  │  └───────────────────────────────────────────────────────────┘│      │
│  └───────────────────────────────────────────────────────────────┘      │
│                                                                         │
│  ┌──────────┐                   ┌──────────────────────┐               │
│  │ RabbitMQ │                   │ Email / SMS Provider  │               │
│  │ (Events) │                   └──────────────────────┘               │
│  └──────────┘                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

### Pourquoi une architecture polyglotte ?

| Décision | Justification |
|---|---|
| Java/Spring Boot pour MS1–MS4 | Écosystème mature, Spring Cloud intégré (Eureka, OpenFeign, Gateway) |
| PostgreSQL pour MS4 | Données d'inventaire nécessitant persistance durable et intégrité relationnelle |
| Python/FastAPI pour MS5 | Écosystème IA/ML natif (scikit-learn, Transformers, numpy, pandas) |
| MongoDB pour MS5 | Modèle documentaire adapté aux payloads d'événements de structure variable |
| RabbitMQ comme broker | Découplage total : les producteurs Java communiquent nativement avec le consommateur Python |

---

## 3. Les 5 microservices

### 🔥 MS1 — Fire Reporting & Monitoring

| Propriété | Valeur |
|---|---|
| **Responsable** | Étudiant 1 |
| **Stack** | Java / Spring Boot / H2 |
| **Entités** | FireReport, FireLocation, FireImage, FireStatusHistory |
| **Événements publiés** | `FIRE_REPORTED`, `FIRE_STATUS_CHANGED` |
| **Appels synchrones** | ↔ MS3 (zone info), ← MS2 (vérification signalement) |

### 🚒 MS2 — Volunteer & Intervention Management

| Propriété | Valeur |
|---|---|
| **Responsable** | Étudiant 2 |
| **Stack** | Java / Spring Boot / H2 |
| **Entités** | Volunteer, Skill, Team, TeamMember, Intervention |
| **Événements publiés** | `VOLUNTEER_ASSIGNED`, `INTERVENTION_COMPLETED` |
| **Appels synchrones** | → MS1 (vérifier signalement), ↔ MS4 (ressources) |

### 🌳 MS3 — Forest Management & Risk Assessment

| Propriété | Valeur |
|---|---|
| **Responsable** | Étudiant 3 |
| **Stack** | Java / Spring Boot / H2 |
| **Entités** | Forest, ForestZone, Vegetation, EnvironmentalData, RiskAssessment |
| **Événements publiés** | `HIGH_RISK_DETECTED` |
| **Appels synchrones** | ↔ MS1 (zone info) |

### 🔧 MS4 — Equipment & Resource Management *(NOUVEAU)*

| Propriété | Valeur |
|---|---|
| **Responsable** | Étudiant 4 |
| **Stack** | Java / Spring Boot / PostgreSQL |
| **Entités** | Equipment, Vehicle, ResourceAssignment, MaintenanceRecord |
| **Événements publiés** | `RESOURCE_ASSIGNED`, `MAINTENANCE_OVERDUE` |
| **Appels synchrones** | → MS2 (vérifier intervention), ← MS2 (ressources dispo) |

### 🤖 MS5 — AI-Powered Notification & Event Management *(REFONTE IA)*

| Propriété | Valeur |
|---|---|
| **Responsable** | Partagé (4 étudiants) |
| **Stack** | Python 3.11+ / FastAPI / MongoDB |
| **IA** | scikit-learn (Priority + Anomaly) + Transformers (NLP) |
| **Collections** | Notification, DeliveryAttempt, ProcessedEvent |
| **Événements consommés** | 7 types (depuis MS1, MS2, MS3, MS4) |

---

## 4. Modèles de données

### MS1 — `fire_db` (H2)

```
fire_reports ──1:1── fire_locations
             ──1:N── fire_images
             ──1:N── fire_status_history
```

### MS2 — `volunteer_db` (H2)

```
volunteers ──N:N── skills (via volunteer_skills)
           ──1:N── team_members
teams      ──1:N── team_members
           ──1:N── interventions
```

### MS3 — `forest_db` (H2)

```
forests      ──1:N── forest_zones
forest_zones ──1:N── vegetation
             ──1:N── environmental_data
             ──1:N── risk_assessments
```

### MS4 — `equipment_db` (PostgreSQL)

```
equipment ──1:N── resource_assignments
          ──1:N── maintenance_records
vehicles  ──1:N── resource_assignments
          ──1:N── maintenance_records
```

### MS5 — `notification_db` (MongoDB)

```
notifications ──1:N── delivery_attempts
processed_events (idempotency index on event_id)
```

---

## 5. Communications inter-services

### Appels synchrones (REST / OpenFeign)

```
MS1 ←──── OpenFeign ────→ MS3     (consultation zone forestière)
MS2 ────→ OpenFeign ────→ MS1     (vérification signalement)
MS4 ────→ OpenFeign ────→ MS2     (vérification intervention)
MS2 ────→ OpenFeign ────→ MS4     (ressources disponibles)
```

### Appels asynchrones (RabbitMQ → MS5)

| Événement | Source | Routing Key | Queue |
|---|---|---|---|
| `FIRE_REPORTED` | MS1 | `fire.reported` | `notification.fire` |
| `FIRE_STATUS_CHANGED` | MS1 | `fire.status.changed` | `notification.fire` |
| `VOLUNTEER_ASSIGNED` | MS2 | `volunteer.assigned` | `notification.volunteer` |
| `INTERVENTION_COMPLETED` | MS2 | `intervention.completed` | `notification.volunteer` |
| `HIGH_RISK_DETECTED` | MS3 | `risk.high` | `notification.risk` |
| `RESOURCE_ASSIGNED` | MS4 | `resource.assigned` | `notification.equipment` |
| `MAINTENANCE_OVERDUE` | MS4 | `maintenance.overdue` | `notification.equipment` |

**Exchange :** `forest.events` (topic) | **DLX :** `forest.events.dlx`

### Enveloppe commune des événements

```json
{
  "eventId": "uuid",
  "eventType": "FIRE_REPORTED",
  "eventVersion": 1,
  "occurredAt": "2026-12-12T09:30:00Z",
  "producer": "ms1-fire-reporting",
  "aggregateId": "resource-id",
  "correlationId": "workflow-id",
  "payload": { ... }
}
```

---

## 6. Pipeline IA de MS5

Chaque événement consommé traverse un pipeline en 7 étapes :

```
Événement → Idempotency → AI Priority → NLP Summary → Anomaly → Create → Dispatch → Track
  RabbitMQ    Check        Scoring       Generation    Detection  Notif    Email/SMS  History
                          (scikit-learn) (Transformers) (IsoForest)
```

### Modules IA

| Module | Input | Output | Technologie |
|---|---|---|---|
| **Priority Scorer** | event_type + payload | LOW / MEDIUM / HIGH / CRITICAL | scikit-learn Random Forest |
| **Event Summarizer** | event_type + payload | Message lisible en français | Templates + Transformers (BART) |
| **Anomaly Detector** | event_type + payload + historique | true / false | Isolation Forest + seuils statistiques |

### Exemples de valeur ajoutée IA

- Un `FIRE_REPORTED` reçoit automatiquement la priorité **HIGH** et un résumé NLP formaté.
- 10+ signalements en 24h depuis la même zone → **anomalie détectée** → escalade automatique.
- Un `HIGH_RISK_DETECTED` avec score > 80 → priorité **CRITICAL** → SMS en plus de l'email.
- Un `MAINTENANCE_OVERDUE` → priorité **MEDIUM** ou **HIGH** selon le nombre de jours de retard.

---

## 7. API REST — Contrats

### MS1 — Fire Reporting

| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/fires` | Créer un signalement |
| GET | `/api/fires` | Lister/filtrer les signalements |
| GET | `/api/fires/{id}` | Détail d'un signalement |
| PUT | `/api/fires/{id}` | Modifier un signalement |
| PATCH | `/api/fires/{id}/status` | Changer le statut |
| POST | `/api/fires/{id}/images` | Ajouter une image |
| GET | `/api/fires/{id}/history` | Historique du statut |

### MS2 — Volunteer & Intervention

| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/volunteers` | Inscrire un volontaire |
| GET | `/api/volunteers` | Lister les volontaires |
| GET/PUT | `/api/volunteers/{id}` | Consulter/modifier |
| PATCH | `/api/volunteers/{id}/availability` | Modifier disponibilité |
| POST | `/api/teams` | Créer une équipe |
| POST | `/api/teams/{id}/members` | Ajouter un membre |
| POST | `/api/interventions` | Créer une intervention |
| POST | `/api/interventions/{id}/assign` | Affecter une équipe |
| PATCH | `/api/interventions/{id}/status` | Changer le statut |

### MS3 — Forest & Risk

| Méthode | Endpoint | Description |
|---|---|---|
| POST/GET | `/api/forests` | Gérer les forêts |
| POST | `/api/forests/{id}/zones` | Créer une zone |
| POST | `/api/zones/{id}/vegetation` | Ajouter végétation |
| POST | `/api/zones/{id}/environmental-data` | Ajouter mesures |
| POST | `/api/zones/{id}/risk-assessments` | Calculer le risque |
| GET | `/api/zones/{id}/risk-assessments` | Historique risques |

### MS4 — Equipment & Resource

| Méthode | Endpoint | Description |
|---|---|---|
| POST/GET | `/api/equipment` | Gérer les équipements |
| GET/PUT | `/api/equipment/{id}` | Consulter/modifier |
| PATCH | `/api/equipment/{id}/status` | Changer le statut |
| POST/GET | `/api/vehicles` | Gérer les véhicules |
| GET/PUT | `/api/vehicles/{id}` | Consulter/modifier |
| POST | `/api/resource-assignments` | Affecter une ressource |
| PATCH | `/api/resource-assignments/{id}/status` | Modifier statut affectation |
| POST | `/api/maintenance-records` | Créer un enregistrement maintenance |
| GET | `/api/equipment/{id}/maintenance` | Historique maintenance |

### MS5 — AI Notification (FastAPI)

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/api/notifications` | Lister les notifications |
| GET | `/api/notifications/{id}` | Détail d'une notification |
| GET | `/api/notifications/history` | Historique de livraison |
| GET | `/api/notifications/analytics` | **Statistics IA** (priorités, anomalies) |
| POST | `/api/notifications/test` | Test d'envoi (protégé) |

---

## 8. Infrastructure & DevOps

### Docker Compose

| Service | Image | Port |
|---|---|---|
| RabbitMQ | `rabbitmq:3-management` | 5672 / 15672 |
| Keycloak | `quay.io/keycloak/keycloak:latest` | 8080 |
| MongoDB | `mongo:7` | 27017 |
| PostgreSQL | `postgres:16-alpine` | 5432 |

### Variables d'environnement (`.env.example`)

- RabbitMQ : `RABBITMQ_DEFAULT_USER`, `RABBITMQ_DEFAULT_PASS`
- Keycloak : `KEYCLOAK_ADMIN`, `KEYCLOAK_ADMIN_PASSWORD`
- MongoDB : `MONGO_USER`, `MONGO_PASSWORD`, `MONGO_URL`
- PostgreSQL : `EQUIPMENT_DB_NAME`, `EQUIPMENT_DB_USER`, `EQUIPMENT_DB_PASSWORD`
- MS5 AI : `AI_PRIORITY_MODEL_PATH`, `AI_SUMMARIZER_MODEL`, `AI_ANOMALY_THRESHOLD`
- Email : `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`

---

## 9. Frontend Angular

### Structure des modules

```
src/app/
├── core/
│   ├── auth/              ← Keycloak integration
│   ├── guards/            ← Route protection
│   ├── interceptors/      ← JWT injection, error handling
│   └── services/          ← Shared API services
├── shared/
│   ├── components/        ← Reusable UI components
│   └── models/            ← TypeScript interfaces
└── features/
    ├── fires/             ← MS1 — Fire reporting UI
    ├── volunteers/        ← MS2 — Volunteer management
    ├── teams/             ← MS2 — Team management
    ├── interventions/     ← MS2 — Intervention tracking
    ├── forests/           ← MS3 — Forest management
    ├── zones/             ← MS3 — Zone management
    ├── risk-assessments/  ← MS3 — Risk visualization
    ├── equipment/         ← MS4 — Equipment & vehicles
    └── notifications/     ← MS5 — Notification center + AI analytics
```

### Espaces utilisateur

| Espace | Fonctionnalités clés |
|---|---|
| **Citoyen** | Formulaire de signalement, suivi d'alertes |
| **Volontaire** | Dashboard personnel, disponibilités, missions |
| **Coordinateur** | Tour de contrôle : signalements, équipes, interventions, ressources |
| **Forestier** | Cartographie, relevés, indices de risque |
| **Logistique** | Inventaire, affectations, maintenance |
| **Notifications IA** | Alertes temps réel, historique, analytics IA |

---

## 10. Sécurité

### Rôles Keycloak

| Rôle | Accès |
|---|---|
| `CITIZEN` | Signalements personnels |
| `VOLUNTEER` | Profil et affectations |
| `COORDINATOR` | Signalements, équipes, interventions, ressources |
| `FOREST_MANAGER` | Forêts, zones, évaluations |
| `LOGISTICS_MANAGER` | Équipements, véhicules, maintenance |
| `ADMIN` | Administration transversale + analytics IA |

### Règles

- HTTPS en production
- Validation des entrées côté serveur
- Vérification des droits au niveau endpoint et ressource
- CORS restreint aux origines nécessaires
- Secrets externalisés (jamais dans Git)
- Endpoints d'administration protégés

---

## 11. Répartition de l'équipe

| Étudiant | Service individuel | Contribution MS5 (partagé) |
|---|---|---|
| Étudiant 1 | MS1 — Fire Reporting | Intégration producteur MS1 + tests événements |
| Étudiant 2 | MS2 — Volunteer & Intervention | Topologie RabbitMQ + tests consommateurs |
| Étudiant 3 | MS3 — Forest & Risk | Pipeline IA (Priority Scorer + Anomaly Detector) |
| Étudiant 4 | MS4 — Equipment & Resource | Modèle MongoDB + API historique/analytics |

**Responsabilités transversales (tous) :** conventions de code, contrats API/événements, API Gateway, Eureka, Keycloak, Docker, frontend/backend integration, sécurité, tests d'intégration, documentation.

---

## 12. Structure du dépôt

```
forest-fire-management/
├── Backend/
│   ├── ms1-fire-reporting/           ← Java / Spring Boot / H2
│   │   └── src/main/java/com/project/fire/
│   │       ├── controller/  ├── service/     ├── repository/
│   │       ├── entity/      ├── dto/request/ ├── dto/response/
│   │       ├── mapper/      ├── client/      ├── event/publisher/
│   │       ├── config/      └── exception/
│   │
│   ├── ms2-volunteer-intervention/   ← Java / Spring Boot / H2
│   │   └── src/main/java/com/project/volunteer/  [même structure]
│   │
│   ├── ms3-forest-risk/              ← Java / Spring Boot / H2
│   │   └── src/main/java/com/project/forest/     [même structure]
│   │
│   ├── ms4-equipment-resource/       ← Java / Spring Boot / PostgreSQL
│   │   └── src/main/java/com/project/equipment/  [même structure]
│   │
│   ├── ms5-notification/             ← Python / FastAPI / MongoDB / AI
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── api/routes/notifications.py
│   │   │   ├── core/config.py
│   │   │   ├── models/notification.py
│   │   │   ├── services/
│   │   │   │   ├── notification_service.py
│   │   │   │   └── ai/
│   │   │   │       ├── priority_scorer.py
│   │   │   │       ├── event_summarizer.py
│   │   │   │       └── anomaly_detector.py
│   │   │   ├── consumers/rabbitmq_consumer.py
│   │   │   ├── providers/email_provider.py
│   │   │   └── db/mongodb.py
│   │   ├── ai_models/
│   │   ├── tests/
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   └── infrastructure/
│       ├── api-gateway/
│       ├── discovery-server/
│       ├── config-server/
│       ├── keycloak/
│       ├── docker-compose.yml
│       └── .env.example
│
├── Frontend/
│   └── forest-fire-angular/src/app/
│       ├── core/     (auth, guards, interceptors, services)
│       ├── shared/   (components, models)
│       └── features/ (fires, volunteers, teams, interventions,
│                      forests, zones, risk-assessments,
│                      equipment, notifications)
│
├── Documentation/
│   ├── AI-Guides/
│   ├── Diagrams/
│   │   └── ALL-DIAGRAMS-FINAL.md
│   ├── Technical-Documentation/
│   │   ├── TECHNICAL-DESIGN-FOREST-FIRE-MANAGEMENT.md
│   │   └── api-contracts.md
│   └── Presentation/
│
├── forest_fire_management_system_architecture_use_cases.md
└── PROJECT-SUMMARY.md              ← CE FICHIER
```

---

## 13. Scénario end-to-end

```
1. 👤 Citoyen signale un feu          → MS1 crée le signalement
2. 🔥 MS1 publie FIRE_REPORTED        → RabbitMQ
3. 🤖 MS5 reçoit l'événement          → Pipeline IA :
   ├── Priority Scorer : HIGH
   ├── NLP Summarizer : "🔥 Nouveau signalement near (36.8, 10.2)"
   └── Anomaly Detector : false
4. 📧 MS5 envoie l'alerte             → Coordinateur notifié
5. 🌳 Responsable vérifie le risque   → MS3 calcule le score
6. ⚠️ MS3 publie HIGH_RISK_DETECTED   → MS5 → Alerte CRITICAL
7. 👨‍💼 Coordinateur crée intervention  → MS2 affecte l'équipe
8. 🚒 MS2 publie VOLUNTEER_ASSIGNED   → MS5 → Notification volontaires
9. 🔧 Coordinateur affecte ressources → MS4 affecte véhicule + équipement
10. 📦 MS4 publie RESOURCE_ASSIGNED   → MS5 → Notification logistique
11. 🏃 Intervention en cours           → Statuts évoluent
12. ✅ Coordinateur clôture            → MS2 publie INTERVENTION_COMPLETED
13. 🔙 Ressources retournées          → MS4 met à jour l'inventaire
14. 🔧 Maintenance détectée en retard → MS4 publie MAINTENANCE_OVERDUE
15. 🤖 MS5 détecte anomalie (opt.)    → Alerte IA escaladée
```

---

## 14. Diagrammes de référence

Tous les diagrammes Mermaid sont consolidés dans :

📁 `Documentation/Diagrams/ALL-DIAGRAMS-FINAL.md`

| # | Diagramme | Section |
|---|---|---|
| 1 | Architecture globale polyglotte | Section 1 |
| 2 | MS1 — Classes FireReport | Section 2.1 |
| 3 | MS1 — Séquence signalement | Section 2.2 |
| 4 | MS2 — Classes Volunteer/Intervention | Section 3.1 |
| 5 | MS2 — Séquence affectation | Section 3.2 |
| 6 | MS3 — Classes Forest/Risk | Section 4.1 |
| 7 | MS3 — Séquence risque élevé | Section 4.2 |
| 8 | **MS4 — Classes Equipment/Resource** | **Section 5.1** |
| 9 | **MS4 — Séquence affectation ressource** | **Section 5.3** |
| 10 | **MS4 — Séquence maintenance overdue** | **Section 5.4** |
| 11 | **MS5 — Classes Notification + AI** | **Section 6.1** |
| 12 | **MS5 — Pipeline IA flowchart** | **Section 6.2** |
| 13 | **MS5 — Topologie RabbitMQ (4 queues)** | **Section 6.4** |
| 14 | MS5 — Séquence traitement IA | Section 6.5 |
| 15 | Communications inter-services | Section 7 |
| 16 | **Séquence globale (5 MS)** | **Section 8** |
| 17 | **Contrat événements (7 types)** | **Section 9** |
| 18 | **Diagramme de classes global consolidé** | **Section 10** |

---

> 💡 **Pour la soutenance :** Déroulez le scénario end-to-end complet (§13) pour démontrer la cohérence fonctionnelle et technique de l'architecture polyglotte : signalement → évaluation du risque → affectation humaine et matérielle → pipeline IA → notification → maintenance.
