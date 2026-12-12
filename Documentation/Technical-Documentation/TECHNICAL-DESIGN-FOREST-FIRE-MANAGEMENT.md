# Forest Fire Management System
## Document technique de conception — Version 2.0

**Version :** 2.0  
**Statut :** Document de conception pour le dépôt GitHub  
**Périmètre :** MS1, MS2, MS3, MS4 et MS5-AI  
**Répartition :** MS1, MS2, MS3 et MS4 sont individuels ; MS5 est développé collectivement.  
**Architecture polyglotte :** Java/Spring Boot (MS1–MS4) + Python/FastAPI avec IA (MS5)

> Ce document formalise la conception cible. Les endpoints, noms de tables et payloads sont des contrats proposés. Les éléments non encore décidés sont signalés.

---

# 1. Présentation du sujet

## 1.1 Contexte

Les incendies de forêt nécessitent une circulation rapide d'informations entre les personnes qui signalent un départ de feu, les coordinateurs, les volontaires, les responsables logistiques et les gestionnaires forestiers. Une plateforme modulaire et intelligente permet de structurer ces flux.

## 1.2 Description du projet

**Forest Fire Management System** est une application web distribuée destinée à centraliser la gestion des signalements d'incendie, la coordination des volontaires et des interventions, la gestion du parc d'équipements et de véhicules, la gestion des zones forestières et l'évaluation du risque, ainsi que l'envoi de notifications intelligentes alimentées par l'IA.

L'application est organisée en **5 microservices** avec une architecture **polyglotte** :

- **MS1 — Fire Reporting & Monitoring :** signalements, localisation, images et suivi de statut. *(Java / Spring Boot / H2)*
- **MS2 — Volunteer & Intervention Management :** volontaires, compétences, disponibilités, équipes et interventions. *(Java / Spring Boot / H2)*
- **MS3 — Forest Management & Risk Assessment :** forêts, zones, végétation, données environnementales et évaluations de risque. *(Java / Spring Boot / H2)*
- **MS4 — Equipment & Resource Management :** équipements, véhicules, affectations de ressources et maintenance. *(Java / Spring Boot / PostgreSQL)*
- **MS5 — AI-Powered Notification & Event Management :** traitement IA des événements et notifications ; responsabilité partagée. *(Python / FastAPI / MongoDB / scikit-learn + Transformers)*

Le frontend communique avec les services via une **API Gateway**. Les services se découvrent via **Eureka**. **Keycloak** assure l'authentification et la gestion des rôles avec des jetons JWT. Les appels synchrones utilisent REST/OpenFeign et les échanges asynchrones utilisent RabbitMQ.

## 1.3 Problématique

Comment fournir une plateforme modulaire et polyglotte permettant de signaler et suivre les incendies, de coordonner les volontaires, de gérer les ressources matérielles, de gérer les informations forestières et d'évaluer les risques, tout en intégrant l'intelligence artificielle pour optimiser les notifications ?

## 1.4 Objectifs

1. Permettre la création et le suivi de signalements géolocalisés.
2. Centraliser les informations nécessaires à la gestion des volontaires.
3. Faciliter la constitution des équipes et le suivi des interventions.
4. Gérer l'inventaire des équipements et véhicules et piloter les affectations matérielles.
5. Structurer les informations relatives aux forêts et à leurs zones.
6. Enregistrer les données environnementales et produire une évaluation de risque explicable.
7. Notifier les acteurs concernés avec un pipeline IA : scoring de priorité, résumé NLP, détection d'anomalies.
8. Démontrer une architecture polyglotte (Java + Python) communicant via REST et AMQP.
9. Séparer les domaines métier et les bases de données.

## 1.5 Périmètre et limites

Le périmètre comprend MS1, MS2, MS3, MS4 et MS5. MS5 est commun aux quatre étudiants et utilise une stack technologique différente (Python/FastAPI) pour démontrer l'interopérabilité.

---

# 2. Acteurs et fonctionnalités

## 2.1 Citoyen / Reporter

Fonctionnalités : créer un signalement, fournir une position GPS, joindre des photographies, consulter et suivre ses signalements.

## 2.2 Volontaire

Fonctionnalités : consulter et modifier son profil, déclarer ses compétences, mettre à jour sa disponibilité, consulter ses affectations et interventions.

## 2.3 Coordinateur

Fonctionnalités : consulter et filtrer les signalements, vérifier un signalement, faire évoluer le statut, consulter les volontaires, créer des équipes, créer une intervention, affecter une équipe, affecter des ressources matérielles, suivre et clôturer une intervention.

## 2.4 Responsable forestier

Fonctionnalités : créer et modifier une forêt, gérer les zones, renseigner la végétation, enregistrer des données environnementales, lancer une évaluation de risque, consulter l'historique.

## 2.5 Responsable logistique

Fonctionnalités : enregistrer et modifier les équipements et véhicules, consulter l'inventaire, affecter des ressources aux interventions, enregistrer les opérations de maintenance, consulter l'historique de maintenance, identifier les maintenances en retard.

## 2.6 Administrateur

Fonctionnalités : administrer les utilisateurs et rôles dans Keycloak, superviser le fonctionnement des services, consulter les analytics IA de MS5.

## 2.7 Matrice acteurs / fonctionnalités

| Fonctionnalité | Citoyen | Volontaire | Coordinateur | Resp. forestier | Resp. logistique | Admin |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Créer un signalement | ✅ | — | ✅ | — | — | — |
| Suivre ses signalements | ✅ | — | ✅ | — | — | — |
| Gérer le statut d'un signalement | — | — | ✅ | — | — | — |
| Gérer son profil volontaire | — | ✅ | — | — | — | — |
| Gérer compétences/disponibilités | — | ✅ | Consultation | — | — | — |
| Créer/gérer équipes | — | — | ✅ | — | — | — |
| Créer/gérer interventions | — | — | ✅ | — | — | — |
| Gérer forêts et zones | — | — | — | ✅ | — | — |
| Saisir données environnementales | — | — | — | ✅ | — | — |
| Consulter/calculer le risque | — | — | Consultation | ✅ | — | — |
| Gérer équipements/véhicules | — | — | — | — | ✅ | — |
| Affecter ressources matérielles | — | — | ✅ | — | ✅ | — |
| Gérer la maintenance | — | — | — | — | ✅ | — |
| Consulter notifications | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Consulter analytics IA | — | — | ✅ | — | — | ✅ |

---

# 3. Découpage en microservices

## 3.1 Vue synthétique

| Service | Nom | Responsable | Stack | Données propriétaires |
|---|---|---|---|---|
| MS1 | Fire Reporting & Monitoring | Étudiant 1 | Java / Spring Boot / H2 | Signalements, positions, images, historique statuts |
| MS2 | Volunteer & Intervention Management | Étudiant 2 | Java / Spring Boot / H2 | Volontaires, compétences, équipes, interventions |
| MS3 | Forest Management & Risk Assessment | Étudiant 3 | Java / Spring Boot / H2 | Forêts, zones, végétation, mesures, évaluations |
| MS4 | Equipment & Resource Management | Étudiant 4 | Java / Spring Boot / PostgreSQL | Équipements, véhicules, affectations, maintenance |
| MS5 | AI-Powered Notification | Collectif | Python / FastAPI / MongoDB | Notifications, tentatives, événements traités, analytics IA |

## 3.2 Principe de séparation

Chaque service possède son modèle métier, sa base de données, expose ses fonctionnalités par API, publie les événements dont il est propriétaire et ne lit ni ne modifie directement les tables d'un autre service.

## 3.3 MS4 — Equipment & Resource Management (NOUVEAU)

**Mission :** Gérer le cycle de vie des équipements et véhicules d'intervention, et piloter les affectations de ressources matérielles.

Responsabilités :
- Gérer l'inventaire des équipements (pompes, lances, radios, tronçonneuses…).
- Gérer la flotte de véhicules (camions-citernes, 4x4, hélicoptères…).
- Créer et suivre les affectations de ressources aux interventions.
- Vérifier auprès de MS2 qu'une intervention existe avant l'affectation.
- Enregistrer et planifier les opérations de maintenance.
- Publier `RESOURCE_ASSIGNED` et `MAINTENANCE_OVERDUE`.

Limites :
- Ne gère pas les signalements, les volontaires ni les forêts.
- Ne crée pas d'interventions.
- N'envoie pas directement les e-mails/SMS.

## 3.4 MS5 — AI-Powered Notification (MISE À JOUR MAJEURE)

**Mission :** Traiter les événements publiés par MS1–MS4 et produire des notifications intelligentes via un pipeline IA.

**Stack différente :** Python 3.11+ / FastAPI / MongoDB / scikit-learn + Hugging Face Transformers

**Capacités IA :**

| Module | Technologie | Description |
|---|---|---|
| Priority Scorer | scikit-learn (Random Forest / Gradient Boosting) | Classification automatique de l'urgence (LOW/MEDIUM/HIGH/CRITICAL) |
| Event Summarizer | Hugging Face Transformers (BART / T5) | Génération de résumés lisibles à partir des payloads d'événements |
| Anomaly Detector | scikit-learn (Isolation Forest) | Détection de patterns inhabituels (pics, clusters géographiques) |
| Intelligent Router | Scoring personnalisé | Sélection des destinataires et canaux selon le contexte |

Responsabilités :
- Consommer les événements RabbitMQ (7 types).
- Appliquer le pipeline IA : scoring → NLP → anomalie.
- Créer les notifications enrichies.
- Envoyer les messages via un fournisseur configuré.
- Conserver le statut, l'historique et les analytics IA.

---

# 4. Données gérées par chaque service

## 4.1 MS1 — Base `fire_db` (H2)

| Table | Champs principaux |
|---|---|
| `fire_reports` | `id`, `title`, `description`, `status`, `reporter_id`, `reported_at`, `updated_at` |
| `fire_locations` | `id`, `fire_report_id`, `latitude`, `longitude`, `address` |
| `fire_images` | `id`, `fire_report_id`, `image_url`, `storage_key`, `uploaded_at` |
| `fire_status_history` | `id`, `fire_report_id`, `old_status`, `new_status`, `changed_by`, `changed_at`, `comment` |

## 4.2 MS2 — Base `volunteer_db` (H2)

| Table | Champs principaux |
|---|---|
| `volunteers` | `id`, `first_name`, `last_name`, `email`, `phone`, `availability_status`, `created_at` |
| `skills` | `id`, `name`, `description` |
| `volunteer_skills` | `volunteer_id`, `skill_id`, `level` |
| `teams` | `id`, `name`, `specialization`, `status`, `created_at` |
| `team_members` | `id`, `team_id`, `volunteer_id`, `member_role`, `joined_at` |
| `interventions` | `id`, `fire_report_id`, `team_id`, `status`, `start_date`, `end_date`, `notes` |

## 4.3 MS3 — Base `forest_db` (H2)

| Table | Champs principaux |
|---|---|
| `forests` | `id`, `name`, `region`, `area`, `forest_type`, `created_at` |
| `forest_zones` | `id`, `forest_id`, `name`, `latitude`, `longitude`, `area` |
| `vegetation` | `id`, `zone_id`, `vegetation_type`, `density`, `description` |
| `environmental_data` | `id`, `zone_id`, `temperature`, `humidity`, `wind_speed`, `source`, `recorded_at` |
| `risk_assessments` | `id`, `zone_id`, `risk_score`, `risk_level`, `formula_version`, `assessed_at` |

## 4.4 MS4 — Base `equipment_db` (PostgreSQL)

| Table | Champs principaux |
|---|---|
| `equipment` | `id`, `name`, `type`, `serial_number`, `status`, `location`, `acquisition_date`, `last_maintenance_date`, `next_maintenance_date` |
| `vehicles` | `id`, `registration_number`, `vehicle_type`, `model`, `capacity`, `status`, `mileage`, `location` |
| `resource_assignments` | `id`, `intervention_id`, `equipment_id`, `vehicle_id`, `status`, `assigned_at`, `returned_at`, `notes` |
| `maintenance_records` | `id`, `equipment_id`, `vehicle_id`, `maintenance_type`, `description`, `status`, `scheduled_date`, `completed_date`, `cost`, `performed_by` |

Relations :
- `equipment` 1 — N `resource_assignments` ;
- `vehicles` 1 — N `resource_assignments` ;
- `equipment` 1 — N `maintenance_records` ;
- `vehicles` 1 — N `maintenance_records`.

`intervention_id` est une référence externe vers MS2, pas une clé étrangère inter-base.

## 4.5 MS5 — Base `notification_db` (MongoDB)

| Collection | Champs principaux |
|---|---|
| `notifications` | `id`, `event_id`, `event_type`, `title`, `message`, `channel`, `status`, `priority` (IA), `ai_summary`, `is_anomalous`, `recipients`, `created_at`, `sent_at` |
| `notification_recipients` | `id`, `user_id`, `email`, `phone` |
| `delivery_attempts` | `id`, `notification_id`, `channel`, `status`, `attempted_at`, `error_message` |
| `processed_events` | `event_id`, `event_type`, `processed_at`, `processing_status` |

MongoDB est choisi pour MS5 car :
- Le modèle documentaire est adapté aux payloads d'événements de structure variable.
- L'écosystème Python/FastAPI fonctionne nativement avec Motor (async MongoDB driver).
- Les analytics IA nécessitent des requêtes d'agrégation flexibles.

---

# 5. Architecture globale

## 5.1 Diversité technologique

| Composant | Technologie | Justification |
|---|---|---|
| MS1–MS3 | Java / Spring Boot / H2 | Microservices classiques, développement rapide |
| MS4 | Java / Spring Boot / PostgreSQL | Base persistante pour les données d'inventaire |
| MS5 | Python / FastAPI / MongoDB | Stack IA native, asyncio pour le traitement événementiel |
| Frontend | Angular | SPA avec modules par fonctionnalité |
| Gateway | Spring Cloud Gateway | Routage et filtrage centralisés |
| Discovery | Eureka | Enregistrement et découverte de services |
| Auth | Keycloak + JWT | Gestion des identités et des rôles |
| Messaging | RabbitMQ | Échanges asynchrones entre services |
| Containers | Docker / Docker Compose | Environnement reproductible |

## 5.2 Communication entre services

| Interaction | Type | Description |
|---|---|---|
| MS1 ↔ MS3 | Synchrone (OpenFeign) | Consultation de la zone forestière |
| MS2 → MS1 | Synchrone (OpenFeign) | Vérification du signalement |
| MS4 → MS2 | Synchrone (OpenFeign) | Vérification de l'intervention |
| MS2 → MS4 | Synchrone (OpenFeign) | Consultation des ressources disponibles |
| MS1 → MS5 | Asynchrone (RabbitMQ) | FIRE_REPORTED, FIRE_STATUS_CHANGED |
| MS2 → MS5 | Asynchrone (RabbitMQ) | VOLUNTEER_ASSIGNED, INTERVENTION_COMPLETED |
| MS3 → MS5 | Asynchrone (RabbitMQ) | HIGH_RISK_DETECTED |
| MS4 → MS5 | Asynchrone (RabbitMQ) | RESOURCE_ASSIGNED, MAINTENANCE_OVERDUE |

---

# 6. Catalogue des événements (mis à jour)

| Événement | Producteur | Consommateur | Routing Key | Queue |
|---|---|---|---|---|
| `FIRE_REPORTED` | MS1 | MS5 | `fire.reported` | `notification.fire` |
| `FIRE_STATUS_CHANGED` | MS1 | MS5 | `fire.status.changed` | `notification.fire` |
| `VOLUNTEER_ASSIGNED` | MS2 | MS5 | `volunteer.assigned` | `notification.volunteer` |
| `INTERVENTION_COMPLETED` | MS2 | MS5 | `intervention.completed` | `notification.volunteer` |
| `HIGH_RISK_DETECTED` | MS3 | MS5 | `risk.high` | `notification.risk` |
| `RESOURCE_ASSIGNED` | MS4 | MS5 | `resource.assigned` | `notification.equipment` |
| `MAINTENANCE_OVERDUE` | MS4 | MS5 | `maintenance.overdue` | `notification.equipment` |

**Exchange :** `forest.events` (type `topic`)  
**Dead Letter Exchange :** `forest.events.dlx`

---

# 7. Sécurité et autorisations

## 7.1 Rôles proposés

| Rôle | Droits principaux |
|---|---|
| `CITIZEN` | Créer et suivre ses signalements |
| `VOLUNTEER` | Gérer ses informations et consulter ses affectations |
| `COORDINATOR` | Gérer signalements, équipes, interventions et ressources |
| `FOREST_MANAGER` | Gérer forêts, zones et évaluations |
| `LOGISTICS_MANAGER` | Gérer équipements, véhicules et maintenance |
| `ADMIN` | Administration transversale et analytics IA |

---

# 8. Technologies retenues

| Technologie | Utilisation |
|---|---|
| Angular | Frontend web |
| Java | Langage backend (MS1–MS4) |
| **Python** | **Langage backend MS5 (IA)** |
| Spring Boot | Framework backend (MS1–MS4) |
| **FastAPI** | **Framework backend MS5** |
| Spring Cloud Gateway | API Gateway |
| Eureka | Découverte des services |
| OpenFeign | Appels REST interservices |
| RabbitMQ | Messagerie asynchrone |
| Keycloak | Authentification et gestion des rôles |
| JWT | Jetons d'accès |
| H2 | Base légère (MS1, MS2, MS3) |
| **PostgreSQL** | **Base persistante (MS4)** |
| **MongoDB** | **Base documentaire (MS5)** |
| **scikit-learn** | **ML : Priority Scoring, Anomaly Detection** |
| **Hugging Face Transformers** | **NLP : Event Summarization** |
| Docker / Docker Compose | Environnement reproductible |
| Git / GitHub | Versionnement et collaboration |
| Mermaid | Diagrammes versionnés dans Markdown |

---

# 9. Organisation du dépôt Git

```text
forest-fire-management/
├── Backend/
│   ├── ms1-fire-reporting/
│   │   └── src/main/java/com/project/fire/
│   │       ├── controller/
│   │       ├── service/
│   │       ├── repository/
│   │       ├── entity/
│   │       ├── dto/request/
│   │       ├── dto/response/
│   │       ├── mapper/
│   │       ├── client/
│   │       ├── event/publisher/
│   │       ├── config/
│   │       └── exception/
│   ├── ms2-volunteer-intervention/
│   │   └── src/main/java/com/project/volunteer/ [même structure]
│   ├── ms3-forest-risk/
│   │   └── src/main/java/com/project/forest/ [même structure]
│   ├── ms4-equipment-resource/
│   │   └── src/main/java/com/project/equipment/ [même structure]
│   ├── ms5-notification/                  ← Python / FastAPI
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── api/routes/
│   │   │   ├── core/
│   │   │   ├── models/
│   │   │   ├── schemas/
│   │   │   ├── services/
│   │   │   │   └── ai/
│   │   │   │       ├── priority_scorer.py
│   │   │   │       ├── event_summarizer.py
│   │   │   │       └── anomaly_detector.py
│   │   │   ├── consumers/
│   │   │   ├── providers/
│   │   │   └── db/
│   │   ├── ai_models/
│   │   ├── tests/
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── infrastructure/
│       ├── api-gateway/
│       ├── discovery-server/
│       ├── config-server/
│       ├── keycloak/
│       ├── docker-compose.yml
│       └── .env.example
├── Frontend/
│   └── forest-fire-angular/src/app/
│       ├── core/auth/
│       ├── core/guards/
│       ├── core/interceptors/
│       ├── core/services/
│       ├── shared/components/
│       ├── shared/models/
│       └── features/
│           ├── fires/
│           ├── volunteers/
│           ├── teams/
│           ├── interventions/
│           ├── forests/
│           ├── zones/
│           ├── risk-assessments/
│           ├── equipment/
│           └── notifications/
└── Documentation/
```

---

# 10. Répartition de l'équipe

## Étudiant 1 — MS1 Fire Reporting & Monitoring
Concevoir DB1, développer les signalements, positions, images, statuts et historique. Publier `FIRE_REPORTED` et `FIRE_STATUS_CHANGED`.

## Étudiant 2 — MS2 Volunteer & Intervention Management
Concevoir DB2, gérer volontaires, compétences, équipes, interventions. Intégrer OpenFeign avec MS1 et MS4. Publier `VOLUNTEER_ASSIGNED` et `INTERVENTION_COMPLETED`.

## Étudiant 3 — MS3 Forest Management & Risk Assessment
Concevoir DB3, gérer forêts, zones, végétation, données environnementales. Documenter et implémenter la formule de risque. Publier `HIGH_RISK_DETECTED`.

## Étudiant 4 — MS4 Equipment & Resource Management
Concevoir DB4 (PostgreSQL), gérer équipements, véhicules, affectations et maintenance. Intégrer OpenFeign avec MS2. Publier `RESOURCE_ASSIGNED` et `MAINTENANCE_OVERDUE`.

## Travail collectif — MS5 AI-Powered Notification
Les quatre étudiants participent à :
- Définir le format commun des événements.
- Configurer RabbitMQ (exchanges, queues, routing keys).
- Développer le pipeline IA (priority scoring, NLP summarization, anomaly detection).
- Implémenter les consommateurs FastAPI et les fournisseurs email/SMS.
- Réaliser les tests end-to-end.

| Contribution MS5 | Étudiant |
|---|---|
| Intégration producteur MS1 + tests événements | Étudiant 1 |
| Topologie RabbitMQ + tests consommateurs | Étudiant 2 |
| Pipeline IA (Priority Scorer + Anomaly Detector) | Étudiant 3 |
| Modèle MongoDB + API historique/analytics | Étudiant 4 |

---

# 11. Scénario de validation global

1. Un citoyen crée un signalement géolocalisé dans MS1.
2. MS1 publie `FIRE_REPORTED`. MS5 applique le pipeline IA et notifie le coordinateur.
3. Le responsable forestier consulte le risque de la zone dans MS3.
4. MS3 publie `HIGH_RISK_DETECTED` si le seuil est atteint. MS5 envoie une alerte priorité CRITICAL.
5. Le coordinateur crée une intervention dans MS2 et vérifie le signalement via MS1.
6. MS2 publie `VOLUNTEER_ASSIGNED`. MS5 notifie les volontaires.
7. Le coordinateur affecte un véhicule et des équipements dans MS4.
8. MS4 vérifie l'intervention via MS2 et publie `RESOURCE_ASSIGNED`.
9. MS5 applique le pipeline IA et notifie les logisticiens.
10. L'intervention se déroule. Le coordinateur clôture dans MS2.
11. MS2 publie `INTERVENTION_COMPLETED`. Les ressources sont retournées dans MS4.
12. Un job planifié dans MS4 détecte une maintenance en retard et publie `MAINTENANCE_OVERDUE`.
13. MS5 détecte l'anomalie (si pattern inhabituel) et envoie l'alerte au responsable logistique.

---

# 12. Conclusion

Forest Fire Management System v2.0 est conçu comme une plateforme **polyglotte et modulaire** couvrant le signalement des incendies, la gestion des volontaires et des interventions, la gestion du parc d'équipements et de véhicules, l'administration des zones forestières et l'évaluation du risque, ainsi que les notifications intelligentes alimentées par l'IA.

La séparation en MS1, MS2, MS3, MS4 et MS5 clarifie la propriété des données et les responsabilités. L'utilisation de **deux stacks technologiques** (Java/Spring Boot + Python/FastAPI) démontre l'interopérabilité dans une architecture microservices. Le pipeline IA de MS5 (scoring de priorité, résumé NLP, détection d'anomalies) apporte une valeur ajoutée intelligente au traitement des événements.

**Périmètre final : MS1 + MS2 + MS3 + MS4 + MS5 (IA, partagé).**
