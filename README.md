# Forest Fire Management System

Plateforme web distribuée dédiée à la gestion des signalements d'incendie, des volontaires, des interventions, des équipements et des ressources, ainsi qu'à l'évaluation des risques forestiers par l'intelligence artificielle.

Le projet repose sur une **architecture microservices polyglotte** composée de cinq microservices métier, d'un frontend Angular et d'une infrastructure de communication basée sur Spring Cloud Gateway, Eureka, Keycloak et RabbitMQ.

> **État du dépôt :** structure initiale préparée pour GitHub. Les dossiers `Backend/` et `Frontend/` constituent les emplacements des applications. La présence d'un dossier ne signifie pas que le microservice correspondant est déjà implémenté.

## 1. Répartition des microservices

Le projet comprend cinq microservices, conformément au document technique de conception.

| Module | Domaine | Technologies | Responsable |
|---|---|---|---|
| MS1 | Fire Reporting & Monitoring | Java / Spring Boot / H2 | Maram |
| MS2 | Volunteer & Intervention Management | Java / Spring Boot / H2 | Louay |
| MS3 | Equipment & Resource Management | Java / Spring Boot / H2 | Bridgeth |
| MS4 | Alert & Mission Dispatch | Java / Spring Boot / H2 | Soumaya |
| **MS5** | **AI Forest Management & Risk Assessment** | **Python / FastAPI / MongoDB / scikit-learn** | **Groupe** |

Les microservices MS1 à MS4 sont développés individuellement. MS5 constitue une contribution collective consacrée à la gestion des données forestières et à l'analyse des risques par IA.

## 2. Architecture générale

L'application adopte une architecture distribuée dans laquelle chaque microservice possède son propre domaine métier, ses API et sa base de données.

### Composants principaux

- **Frontend :** Angular, interface web de la plateforme.
- **API Gateway :** Spring Cloud Gateway, point d'entrée et routage des requêtes vers les microservices.
- **Service Discovery :** Eureka, enregistrement et découverte des microservices.
- **Authentification :** Keycloak avec JWT pour l'authentification et la gestion des tokens.
- **Communication synchrone :** API REST et OpenFeign pour les échanges nécessitant une réponse immédiate.
- **Communication asynchrone :** RabbitMQ pour la transmission des événements métier.
- **Conteneurisation :** Docker Compose pour le déploiement local de l'environnement distribué.

### Architecture des données

Chaque microservice est propriétaire de ses données. Aucun service ne doit accéder directement à la base de données d'un autre microservice.

| Microservice | Base de données | Données principales |
|---|---|---|
| MS1 | H2 — `fire_db` | Signalements, localisations, images et historique des statuts |
| MS2 | H2 — `volunteer_db` | Volontaires, compétences, équipes et interventions |
| MS3 | H2 — `equipment_db` | Équipements, véhicules, affectations et maintenance |
| MS4 | H2 — `notification_db` | Alertes, notifications, destinataires et historique |
| MS5 | MongoDB — `forest_db` | Forêts, zones forestières, végétation, données environnementales et évaluations des risques |

**Important :** les bases H2 sont embarquées indépendamment dans les applications Java. Elles ne nécessitent donc pas de conteneurs de bases de données séparés. MongoDB est utilisé par MS5.

## 3. Responsabilités fonctionnelles

### MS1 — Fire Reporting & Monitoring

Gestion des signalements d'incendies, de leur localisation géographique, des images associées et du suivi de leur évolution.

Entités principales : `FireReport`, `FireLocation`, `FireImage`, `FireStatusHistory`.

### MS2 — Volunteer & Intervention Management

Gestion des volontaires, de leurs compétences, des équipes, de leurs membres et des interventions.

Entités principales : `Volunteer`, `Skill`, `VolunteerSkill`, `Team`, `TeamMember`, `Intervention`.

### MS3 — Equipment & Resource Management

Gestion des équipements, des véhicules, de l'affectation des ressources et du suivi des opérations de maintenance.

Entités principales : `Equipment`, `Vehicle`, `ResourceAssignment`, `MaintenanceRecord`.

### MS4 — Alert & Mission Dispatch

Consommation des événements métier, création et gestion des alertes, gestion des notifications et dispatch des ordres de mission aux équipes concernées.

Entités principales : `Alert`, `Notification`, `NotificationRecipient`, `NotificationHistory`.

### MS5 — AI Forest Management & Risk Assessment

Gestion des forêts, des zones forestières, de la végétation et des données environnementales. Ce microservice exploite un pipeline IA pour évaluer et détecter les risques d'incendie.

Entités principales : `Forest`, `ForestZone`, `Vegetation`, `EnvironmentalData`, `RiskAssessment`.

**Pipeline IA :**

1. **ML Risk Prediction — Random Forest :** prédiction d'un score de risque d'incendie à partir des données météorologiques et des caractéristiques de la végétation.
2. **Fire Weather Index (FWI) :** calcul d'un indice de danger météorologique inspiré du système canadien (FFMC, DMC, ISI, BUI et FWI).
3. **Environmental Anomaly Detection — Isolation Forest :** détection de conditions environnementales inhabituelles.

## 4. Communication inter-microservices

### Communication synchrone — REST / OpenFeign

Les échanges synchrones utilisent des API REST. OpenFeign simplifie les appels HTTP entre les microservices Java.

| Source | Cible | Objectif |
|---|---|---|
| MS1 | MS5 | Consulter le contexte d'une zone forestière |
| MS2 | MS1 | Vérifier l'existence d'un signalement |
| MS3 | MS2 | Vérifier l'existence d'une intervention |
| MS2 | MS3 | Consulter les ressources disponibles |

MS5 expose ses API REST avec FastAPI. Les microservices Java peuvent donc également communiquer avec lui par HTTP.

### Communication asynchrone — RabbitMQ

RabbitMQ assure la transmission asynchrone des événements métier entre les microservices.

Les événements concernent notamment :

- Les signalements et les changements de statut des incendies.
- L'affectation des volontaires et la fin des interventions.
- La détection des risques élevés.
- L'affectation des ressources et les alertes de maintenance.

MS4 consomme les événements concernés afin de créer et gérer les alertes et les notifications.

L'interopérabilité entre Java et Python repose sur un format d'échange commun **JSON**.

> La topologie RabbitMQ (exchanges, routing keys et queues), les événements précis et leurs modalités techniques seront définis pendant la phase d'implémentation.

## 5. Structure du dépôt

```text
forest-fire-management/
├── Backend/
│   ├── ms1-fire-reporting/
│   ├── ms2-volunteer-intervention/
│   ├── ms3-equipment-resource/
│   ├── ms4-notification/
│   ├── ms5-ai-risk-assessment/
│   └── infrastructure/
│       ├── api-gateway/
│       ├── keycloak/
│       └── docker-compose.yml
│
├── Frontend/
│   └── forest-fire-angular/
│
├── Documentation/
│   └── Diagrams/
│
├── README.md
└── .gitignore
```

Cette arborescence représente l'organisation cible du dépôt. Les dossiers peuvent être initialisés progressivement selon l'avancement des développements.

## 6. Prérequis techniques

Les outils nécessaires au développement sont :

| Outil | Utilisation |
|---|---|
| Git | Gestion du code source |
| JDK et Java | Développement des microservices MS1 à MS4 |
| Maven | Gestion des dépendances et compilation Java |
| Python 3.11+ | Développement de MS5 |
| pip | Gestion des dépendances Python |
| Node.js / npm | Développement du frontend Angular |
| Angular CLI | Initialisation et exécution du frontend |
| Docker | Conteneurisation |
| Docker Compose | Démarrage de l'infrastructure locale |

Les versions précises de Java, Spring Boot, Angular et des autres dépendances devront être définies et harmonisées par l'équipe avant l'initialisation des applications.

