# Forest Fire Management System
## Document technique de conception — Version 1.0

**Version :** 1.0  
**Périmètre :** MS1, MS2, MS3, MS4 et MS5 (IA en groupe)  
**Architecture :** Polyglotte — Java/Spring Boot (MS1, MS2, MS3, MS4) + Python/FastAPI (MS5)

---

# 1. Présentation

## 1.1 Description

**Forest Fire Management System** est une application web distribuée organisée en **5 microservices**, suivant une architecture polyglotte.

| Service | Stack | Responsable |
|---|---|---|
| MS1 — Fire Reporting & Monitoring | Java / Spring Boot / H2 | Maram (individuel) |
| MS2 — Volunteer & Intervention Management | Java / Spring Boot / H2 | Louay (individuel) |
| MS3 — Equipment & Resource Management | Java / Spring Boot / H2 | Bridgeth (individuel) |
| MS4 — Alert & Mission Dispatch | Java / Spring Boot / H2 | Soumaya (individuel) |
| **MS5 — AI Forest Management & Risk Assessment** | **Python / FastAPI / MongoDB** | **Groupe** |

**Infrastructure :** Spring Cloud Gateway (API Gateway), Eureka (Service Discovery), Keycloak (Auth/JWT), RabbitMQ (Events), Docker Compose.

## 1.2 Objectifs

1. Gérer les signalements géolocalisés d'incendies.
2. Gérer les volontaires, les équipes et les interventions.
3. Prédire le risque d'incendie grâce à l'IA (ML + FWI + Anomaly Detection).
4. Gérer les équipements, les véhicules et leur maintenance.
5. Gérer les alertes, les notifications et le dispatch des ordres de mission.
6. Démontrer l'interopérabilité entre Java et Python dans une architecture distribuée.

---

# 2. Découpage en microservices

## 2.1 Principe

Chaque microservice possède son propre modèle métier, ses API, ses événements et sa base de données.

Aucun microservice n'accède directement à la base de données d'un autre service. Les échanges se font exclusivement à travers des API REST (communication synchrone) ou des événements RabbitMQ (communication asynchrone).

## 2.2 MS1 — Fire Reporting & Monitoring

**Mission :** Gérer les signalements d'incendies, leur localisation, leurs images et le suivi de leur évolution.

**Stack :** Java / Spring Boot / H2.

**Entités principales :**
- FireReport
- FireLocation
- FireImage
- FireStatusHistory

## 2.3 MS2 — Volunteer & Intervention Management

**Mission :** Gérer les volontaires, leurs compétences, les équipes et les interventions.

**Stack :** Java / Spring Boot / H2.

**Entités principales :**
- Volunteer
- Skill
- VolunteerSkill
- Team
- TeamMember
- Intervention

## 2.4 MS3 — Equipment & Resource Management

**Mission :** Gérer les équipements, les véhicules, l'affectation des ressources et le suivi de leur maintenance.

**Stack :** Java / Spring Boot / H2.

**Entités principales :**
- Equipment
- Vehicle
- ResourceAssignment
- MaintenanceRecord

## 2.5 MS4 — Alert & Mission Dispatch

**Mission :** Consommer les événements métier, créer les alertes, gérer les notifications et dispatcher les ordres de mission aux équipes concernées.

**Stack :** Java / Spring Boot / H2.

**Entités principales :**
- Alert
- Notification
- NotificationRecipient
- NotificationHistory

## 2.6 MS5 — AI Forest Management & Risk Assessment (GROUPE)

**Mission :** Gérer les forêts, les zones forestières et la végétation, et prédire le risque d'incendie à travers un pipeline IA.

**Stack :** Python 3.11+ / FastAPI / MongoDB / scikit-learn.

**Entités principales :**
- Forest
- ForestZone
- Vegetation
- EnvironmentalData
- RiskAssessment

**Pipeline IA :**

1. **ML Risk Prediction (Random Forest)** : prédit le score de risque d'incendie à partir de la température, de l'humidité, du vent, du type et de la densité de végétation et des précipitations.
2. **Fire Weather Index (FWI)** : calcul de l'indice météorologique de danger d'incendie inspiré du système canadien (FFMC, DMC, ISI, BUI, FWI).
3. **Environmental Anomaly Detection (Isolation Forest)** : détecte les conditions environnementales inhabituelles.

---

# 3. Données par microservice

Chaque microservice dispose de sa propre base de données. Les bases H2 des microservices Java sont indépendantes et embarquées dans leurs applications.

| Service | Base | Moteur | Tables / Collections principales |
|---|---|---|---|
| MS1 | `fire_db` | H2 | `fire_reports`, `fire_locations`, `fire_images`, `fire_status_history` |
| MS2 | `volunteer_db` | H2 | `volunteers`, `skills`, `volunteer_skills`, `teams`, `team_members`, `interventions` |
| MS3 | `equipment_db` | H2 | `equipment`, `vehicles`, `resource_assignments`, `maintenance_records` |
| MS4 | `notification_db` | H2 | `alerts`, `notifications`, `notification_recipients`, `notification_history` |
| MS5 | `forest_db` | MongoDB | `forests`, `forest_zones`, `vegetation`, `environmental_data`, `risk_assessments` |

---

# 4. Communications inter-microservices

## 4.1 Communication synchrone (REST / OpenFeign)

Les échanges synchrones utilisent des API REST. OpenFeign est utilisé côté Java pour simplifier les appels HTTP entre microservices.

| Source → Cible | Description |
|---|---|
| MS1 → MS5 | Consulter le contexte d'une zone forestière |
| MS2 → MS1 | Vérifier l'existence d'un signalement |
| MS3 → MS2 | Vérifier l'existence d'une intervention |
| MS2 → MS3 | Consulter les ressources disponibles |

MS5 expose ses API REST avec FastAPI. Les microservices Java peuvent donc également communiquer avec MS5 via des requêtes HTTP, notamment avec OpenFeign.

## 4.2 Communication asynchrone (RabbitMQ)

Les microservices utilisent RabbitMQ pour échanger des événements métier de manière asynchrone.

Les événements concernent notamment :

- Les signalements et changements de statut des incendies.
- L'affectation des volontaires et la fin des interventions.
- La détection des risques élevés.
- L'affectation des ressources et les alertes de maintenance.
- MS4 consomme ces événements afin de gérer les alertes et les notifications.

Interopérabilité Java / Python :

Les microservices Java et Python pourront publier et consommer des événements via RabbitMQ en utilisant un format d'échange commun (JSON).

La topologie des échanges (exchanges, routing keys et queues) ainsi que les modalités techniques seront définies lors de la phase d'implémentation.
---

# 5. Infrastructure

| Composant | Technologie | Rôle |
|---|---|---|
| API Gateway | Spring Cloud Gateway | Point d'entrée et routage des requêtes |
| Service Discovery | Eureka | Découverte des microservices |
| Authentification | Keycloak + JWT | Authentification et gestion des tokens |
| Messaging | RabbitMQ | Communication asynchrone |
| Conteneurisation | Docker Compose | Déploiement et orchestration locale |

## 5.1 Docker Compose

Docker Compose permet de démarrer l'environnement distribué.

**Composants concernés :**
- RabbitMQ : gestion des événements.
- Keycloak : authentification.
- MongoDB : stockage des données de MS5.
- Eureka : découverte des services.
- API Gateway : point d'entrée de l'application.
- MS1, MS2, MS3 et MS4 : microservices Java avec H2 embarqué.
- MS5 : microservice Python avec FastAPI et MongoDB.

**Remarque :** H2 est embarqué dans chaque microservice Java. Il ne nécessite donc pas de conteneur de base de données indépendant.

---

# 6. Technologies

| Technologie | Utilisation |
|---|---|
| Angular | Frontend |
| Java / Spring Boot | MS1, MS2, MS3, MS4 |
| Python / FastAPI | MS5 (IA) |
| Spring Cloud Gateway | API Gateway |
| Eureka | Service Discovery |
| OpenFeign | Appels REST inter-microservices |
| RabbitMQ | Messagerie asynchrone |
| Spring AMQP | Communication Java avec RabbitMQ |
| aio-pika | Communication Python avec RabbitMQ |
| Keycloak + JWT | Authentification |
| H2 | Bases de données des MS1, MS2, MS3 et MS4 |
| MongoDB | Base de données de MS5 |
| scikit-learn | ML : Risk Prediction et Anomaly Detection |
| Docker Compose | Conteneurisation et orchestration locale |

---

# 7. Répartition des responsabilités

| Étudiant | Service individuel | Contribution au MS5 (groupe IA) |
|---|---|---|
| Maram | MS1 — Fire Reporting & Monitoring | Intégration REST MS1 ↔ MS5 et publication des événements |
| Louay | MS2 — Volunteer & Intervention Management | Topologie RabbitMQ et tests inter-services |
| Bridgeth | MS3 — Equipment & Resource Management | Pipeline IA : Risk Predictor, FWI et Anomaly Detection |
| Soumaya | MS4 — Alert & Mission Dispatch | Modèle MongoDB et API REST de MS5 |

---

**Périmètre final du projet :**

- **MS1, MS2, MS3 et MS4 :** développement individuel en Java / Spring Boot.
- **MS5 :** développement collectif en Python / FastAPI, avec MongoDB et intégration du pipeline IA.

L'ensemble forme une architecture distribuée polyglotte, dans laquelle les microservices communiquent via REST et RabbitMQ.