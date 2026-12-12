# 🌲 Forest Fire Management System — Project Summary

> **Version :** 3.0 | **Dernière mise à jour :** Décembre 2026  
> **Architecture :** 5 microservices polyglotte | **Équipe :** 4 étudiants  
> **Stack :** Java/Spring Boot + Python/FastAPI + Angular  
> **MS IA de groupe :** MS3 (Forest & Risk — Python/FastAPI/scikit-learn)

---

## Vue d'ensemble rapide

| Service | Responsable | Stack | Base | Rôle |
|---|---|---|---|---|
| **MS1** | Étudiant 1 | Java / Spring Boot | H2 | Signalements d'incendie |
| **MS2** | Étudiant 2 | Java / Spring Boot | H2 | Volontaires & interventions |
| **MS3** 🤖 | **Groupe** | **Python / FastAPI** | **MongoDB** | **Forêts & risque (IA)** |
| **MS4** | Étudiant 4 | Java / Spring Boot | PostgreSQL | Équipements & ressources |
| **MS5** | Étudiant 3 | Java / Spring Boot | H2 | Alertes & dispatch missions |

**Infrastructure :** API Gateway · Eureka · Keycloak (JWT) · RabbitMQ · Docker Compose  
**Config Server :** ❌ Retiré

---

## Architecture

```
                           ┌────────────┐
                           │  Angular   │
                           │  Frontend  │
                           └─────┬──────┘
                                 │ HTTP/REST
                           ┌─────┴──────┐
                    ┌──────┤ API Gateway ├──────┐
                    │      └─────┬──────┘      │
              ┌─────┴─┐   ┌─────┴─┐   ┌───────┴───┐
              │Keycloak│   │Eureka │   │           │
              └───────┘   └───────┘   │           │
     ┌─────────────────────────────────┴───────────┴────┐
     │                                                   │
  ┌──┴──┐  ┌──────┐  ┌──────────┐  ┌──────┐  ┌────────┐│
  │ MS1 │  │ MS2  │  │ MS3 🤖   │  │ MS4  │  │  MS5   ││
  │Fire │  │Volun.│  │AI Forest │  │Equip.│  │Alert & ││
  │Java │  │Java  │  │Python    │  │Java  │  │Mission ││
  │ H2  │  │ H2   │  │MongoDB   │  │PgSQL │  │Java/H2 ││
  └──┬──┘  └──┬───┘  └──┬───────┘  └──┬───┘  └───┬────┘│
     │        │        │             │          │      │
     └────────┴────────┴─────┬───────┴──────────┘      │
                             │                          │
                       ┌─────┴──────┐                   │
                       │  RabbitMQ  │───────────────────┘
                       └────────────┘      (events → MS5)
```

---

## MS3 — Pipeline IA (microservice de groupe)

```
Données Env + Végétation
         │
    ┌────┴────┐
    │  1. ML  │  scikit-learn Random Forest
    │  Risk   │  → score 0-100 + risk level
    │Predictor│
    └────┬────┘
         │
    ┌────┴────┐
    │  2. FWI │  Fire Weather Index
    │  Calc.  │  → FFMC, DMC, ISI, BUI, FWI
    └────┬────┘
         │
    ┌────┴─────┐
    │ 3. Anomaly│  Isolation Forest + seuils
    │ Detection │  → alertes environnementales
    └────┬──────┘
         │
    ┌────┴──────────┐
    │ RiskAssessment │  → MongoDB
    │  (si HIGH+)   │  → Publish HIGH_RISK_DETECTED
    └───────────────┘
```

**Formule algorithme (fallback ML) :**
- tempFactor × 0.30 + humidityFactor × 0.25 + windFactor × 0.20 + vegetationFactor × 0.15 + rainfallFactor × 0.10
- Seuils : LOW < 40, MEDIUM < 70, HIGH < 85, CRITICAL ≥ 85

---

## Événements RabbitMQ (7 types)

| Événement | Source | → MS5 Queue |
|---|---|---|
| `FIRE_REPORTED` | MS1 | `notification.fire` |
| `FIRE_STATUS_CHANGED` | MS1 | `notification.fire` |
| `VOLUNTEER_ASSIGNED` | MS2 | `notification.volunteer` |
| `INTERVENTION_COMPLETED` | MS2 | `notification.volunteer` |
| `HIGH_RISK_DETECTED` | MS3 (Python) | `notification.risk` |
| `RESOURCE_ASSIGNED` | MS4 | `notification.equipment` |
| `MAINTENANCE_OVERDUE` | MS4 | `notification.equipment` |

**Exchange :** `forest.events` (topic) | **DLX :** `forest.events.dlx`

---

## Communications synchrones

```
MS1 ───REST──→ MS3   (zone forestière info)
MS2 ──OpenFeign──→ MS1   (vérifier signalement)
MS4 ──OpenFeign──→ MS2   (vérifier intervention)
MS2 ──OpenFeign──→ MS4   (ressources disponibles)
```

---

## Répartition de l'équipe

| Étudiant | MS individuel | Contribution MS3 (groupe IA) |
|---|---|---|
| Étudiant 1 | MS1 — Fire Reporting | Intégration REST MS1↔MS3 + publication événements |
| Étudiant 2 | MS2 — Volunteer & Intervention | Topologie RabbitMQ + tests inter-services |
| Étudiant 3 | MS5 — Alert & Mission Dispatch | Modèle MongoDB + API REST de MS3 |
| Étudiant 4 | MS4 — Equipment & Resource | Pipeline IA (Risk Predictor + FWI + Anomaly) |

---

## Structure du dépôt

```
forest-fire-management/
├── Backend/
│   ├── ms1-fire-reporting/           ← Java / Spring Boot / H2
│   │   └── src/main/java/com/project/fire/
│   │       ├── controller/ ├── service/     ├── repository/
│   │       ├── entity/     ├── dto/request/ ├── dto/response/
│   │       ├── mapper/     ├── client/      ├── event/publisher/
│   │       ├── config/     └── exception/
│   ├── ms2-volunteer-intervention/   ← Java / Spring Boot / H2
│   │   └── src/.../volunteer/  [même structure]
│   ├── ms3-forest-risk/              ← Python / FastAPI / MongoDB 🤖
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── api/routes/ (forests, zones, environmental, risk)
│   │   │   ├── core/config.py
│   │   │   ├── models/forest.py
│   │   │   ├── services/ai/
│   │   │   │   ├── risk_predictor.py
│   │   │   │   ├── environmental_analyzer.py
│   │   │   │   └── fire_weather_index.py
│   │   │   ├── events/publisher.py
│   │   │   └── db/mongodb.py
│   │   ├── ai_models/
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   ├── ms4-equipment-resource/       ← Java / Spring Boot / PostgreSQL
│   │   └── src/.../equipment/  [même structure]
│   ├── ms5-notification/             ← Java / Spring Boot / H2
│   │   └── src/.../notification/
│   │       ├── controller/ ├── service/   ├── repository/
│   │       ├── entity/     ├── dto/       ├── mapper/
│   │       ├── consumer/   ├── messaging/ ├── provider/
│   │       ├── config/     └── exception/
│   └── infrastructure/
│       ├── api-gateway/
│       ├── discovery-server/
│       ├── keycloak/
│       ├── docker-compose.yml
│       └── .env.example
├── Frontend/
│   └── forest-fire-angular/src/app/
│       ├── core/ (auth, guards, interceptors, services)
│       ├── shared/ (components, models)
│       └── features/ (fires, volunteers, teams, interventions,
│                      forests, zones, risk-assessments,
│                      equipment, notifications)
├── Documentation/
│   ├── Diagrams/ALL-DIAGRAMS-FINAL.md
│   ├── Technical-Documentation/
│   │   ├── TECHNICAL-DESIGN-FOREST-FIRE-MANAGEMENT.md
│   │   └── api-contracts.md
│   └── AI-Guides/
├── forest_fire_management_system_architecture_use_cases.md
└── PROJECT-SUMMARY.md  ← CE FICHIER
```

---

## Scénario end-to-end

```
 1. 👤 Citoyen signale un feu          → MS1 (Java)
 2. 🔥 MS1 publie FIRE_REPORTED        → RabbitMQ → MS5
 3. 🔔 MS5 crée alerte + notifie       → Email au coordinateur
 4. 🌳 Resp. forestier lance éval. IA  → MS3 (Python)
 5. 🤖 MS3 : ML Prediction + FWI + Anomaly Detection
 6. ⚠️ MS3 publie HIGH_RISK_DETECTED   → RabbitMQ → MS5
 7. 🔔 MS5 crée alerte CRITICAL        → SMS/Email urgent
 8. 👨‍💼 Coordinateur crée intervention  → MS2 (Java)
 9. 🚒 MS2 publie VOLUNTEER_ASSIGNED   → MS5 → dispatch mission
10. 🔧 Coordinateur affecte ressources → MS4 (Java)
11. 📦 MS4 publie RESOURCE_ASSIGNED    → MS5 → notification
12. ✅ Clôture intervention            → MS2 → INTERVENTION_COMPLETED
13. 🔧 Maintenance en retard détectée  → MS4 → MAINTENANCE_OVERDUE
14. 🔔 MS5 notifie le logisticien
```

---

## Rôles Keycloak

| Rôle | Accès principal |
|---|---|
| `CITIZEN` | Signalements personnels |
| `VOLUNTEER` | Profil, compétences, missions |
| `COORDINATOR` | Signalements, équipes, interventions, ressources, alertes |
| `FOREST_MANAGER` | Forêts, zones, évaluations IA |
| `LOGISTICS_MANAGER` | Équipements, véhicules, maintenance |
| `ADMIN` | Administration transversale |

---

## Docker Compose

| Service | Image | Port |
|---|---|---|
| RabbitMQ | `rabbitmq:3-management` | 5672 / 15672 |
| Keycloak | `quay.io/keycloak/keycloak:latest` | 8080 |
| MongoDB (MS3) | `mongo:7` | 27017 |
| PostgreSQL (MS4) | `postgres:16-alpine` | 5432 |

MS1, MS2, MS5 utilisent H2 embarqué (pas de container DB).

---

> 💡 **Soutenance :** Déroulez le scénario end-to-end pour prouver l'interopérabilité Java ↔ Python via RabbitMQ, le pipeline IA de MS3, et la cohérence fonctionnelle de l'architecture.
