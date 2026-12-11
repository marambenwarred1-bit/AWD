# PROJECT.md — Spécification de référence

> **Projet :** Forest Fire Management & Volunteer Coordination System  
> **Module :** AWD — Microservices Architecture  
> **Année :** 2026–2027 · **Équipe :** 3 étudiants  
> **État :** conception et initialisation pour Validation 1

Ce document applique la répartition corrigée confirmée par l'équipe : MS1, MS2, MS3 et MS5 uniquement. Le guide source initial décrivait aussi MS4 ; cette responsabilité et son périmètre sont volontairement retirés ici à la suite de la décision de l'équipe. Ne pas réintroduire MS4 sans validation explicite.

---

## 1. Présentation et objectifs

Les incendies de forêt menacent les personnes, les forêts, les infrastructures et les ressources naturelles. Une réponse efficace nécessite une plateforme qui centralise les signalements, coordonne les volontaires et les interventions, évalue les risques forestiers et informe les personnes concernées.

La solution est une application web organisée en microservices indépendants Spring Boot, avec un frontend Angular. Chaque microservice possède son domaine métier et sa base de données. Les échanges synchrones utilisent REST/OpenFeign lorsqu'une réponse immédiate est requise. Les événements métier et les notifications sont transmis de manière asynchrone via RabbitMQ.

### Objectifs fonctionnels
- Créer et suivre des signalements d'incendie avec localisation et pièces justificatives.
- Gérer les profils, compétences et disponibilités des volontaires.
- Organiser les équipes et suivre les interventions.
- Gérer les forêts, zones, végétation et observations environnementales.
- Calculer et historiser un niveau de risque forestier selon une formule documentée.
- Notifier les utilisateurs concernés lors d'événements importants.
- Fournir un accès centralisé et sécurisé via le frontend et l'API Gateway.

### Acteurs

| Acteur | Besoin principal |
|---|---|
| Citoyen / Reporter | Déclarer un incendie et consulter les informations autorisées |
| Volontaire | Gérer son profil, ses compétences et sa disponibilité |
| Administrateur | Superviser les utilisateurs, rôles et données |
| Gestionnaire forestier | Gérer les forêts/zones et consulter les risques |
| Coordinateur d'intervention | Constituer les équipes et planifier les interventions |

---

## 2. Répartition définitive


- DB1 – MS1: fire_reports, fire_locations, fire_images, fire_status_history.
- DB2 – MS2: volunteers, skills, volunteer_skills, teams, team_members, interventions.
- DB3 – MS3: forests, forest_zones, vegetation, environmental_data, risk_assessments.
- DB5 – MS5 (partagée): notifications, notification_recipients, notification_history, processed_events.

| Étudiant | Responsabilité individuelle | Base |
|---|---|---|
| Étudiant 1 | MS1 — Fire Reporting & Monitoring | H2 — `fire_db` |
| Étudiant 2 | MS2 — Volunteer & Intervention Management | H2 — `volunteer_db` |
| Étudiant 3 | MS3 — Forest Management & Risk Assessment | H2 — `forest_db` |
| Les trois étudiants | MS5 — Notification & Event Management | MongoDB **ou** PostgreSQL — choix unique à valider |

MS5 est une responsabilité collective. La répartition des tâches ne transfère pas la propriété du microservice à un seul étudiant.

### Contribution collective suggérée pour MS5
- Étudiant 1 : publication des événements depuis MS1 et tests producteurs.
- Étudiant 2 : topologie RabbitMQ, intégration des consommateurs et tests du workflow.
- Étudiant 3 : modèle de persistance des notifications, historique et suivi des livraisons.
- Tous : contrats, sécurité, configuration, gestion des erreurs, revue et tests de bout en bout.

---

## 3. Responsabilités et limites des microservices

### MS1 — Fire Reporting & Monitoring (Étudiant 1)
**Responsabilités :** créer, consulter et modifier les signalements ; gérer localisation GPS, métadonnées d'images, descriptions, statuts et historique ; interroger MS3 pour le contexte de zone si nécessaire ; publier `FIRE_REPORTED` et `FIRE_STATUS_CHANGED` après persistance réussie.

**Modèle :** `FireReport`, `FireLocation`, `FireImage`, `FireStatusHistory`, `FireStatus` (`REPORTED`, `VERIFIED`, `IN_PROGRESS`, `CONTROLLED`, `CLOSED`).

**Limites :** ne gère ni volontaires/interventions, ni forêts/risques, ni envoi des notifications. N'accède jamais directement aux bases de MS2, MS3 ou MS5.

### MS2 — Volunteer & Intervention Management (Étudiant 2)
**Responsabilités :** gérer profils, compétences, disponibilités, équipes, membres et interventions ; vérifier auprès de MS1 l'existence d'un signalement avant de créer une intervention liée ; publier `VOLUNTEER_ASSIGNED` et `INTERVENTION_COMPLETED` après persistance réussie.

**Modèle :** `Volunteer`, `Skill`, `Team`, `TeamMember`, `Intervention`, `VolunteerStatus` (`AVAILABLE`, `UNAVAILABLE`, `ON_MISSION`), `InterventionStatus` (`PLANNED`, `ASSIGNED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`).

**Limites :** ne gère ni signalements, ni forêts/risques, ni notifications. Conserve `fireReportId` comme identifiant externe, sans relation JPA distante.

### MS3 — Forest Management & Risk Assessment (Étudiant 3)
**Responsabilités :** gérer forêts, zones, végétation et observations environnementales ; calculer, persister et historiser les évaluations de risque ; exposer les informations de zone utilisées par MS1 ; publier `HIGH_RISK_DETECTED` après persistance d'une évaluation HIGH ou CRITICAL.

**Modèle :** `Forest`, `ForestZone`, `Vegetation`, `EnvironmentalData`, `RiskAssessment`, `RiskLevel` (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).

**Limites :** ne gère ni signalements, ni volontaires/interventions, ni envoi des notifications. La formule de risque doit être documentée et testée ; ne pas la présenter comme un indice scientifique officiel sans méthode validée.

### MS5 — Notification & Event Management (responsabilité partagée)
**Responsabilités :** consommer les événements RabbitMQ ; valider enveloppes et payloads ; déterminer les destinataires selon les données autorisées ; créer les notifications ; envoyer des e-mails et éventuellement des SMS ; suivre `PENDING`, `SENT`, `FAILED` ; gérer idempotence, retries bornés et Dead Letter Queue ; exposer l'historique et un endpoint de test protégé.

**Limites :** ne devient pas propriétaire des données métier des autres services ; ne lit aucune base externe ; ne doit pas bloquer une opération métier si le fournisseur de notification est indisponible ; aucun endpoint public d'envoi vers des destinataires arbitraires.

**Base :** choisir une seule technologie parmi MongoDB et PostgreSQL avant l'implémentation.

---

## 4. Architecture globale Mermaid

```mermaid
flowchart TB
    USERS["Citoyens · Volontaires · Gestionnaires · Administrateurs"]
    FE["Frontend Angular"]
    subgraph HOST["DOCKER HOST — Infrastructure commune"]
        direction TB
        GW["API Gateway<br/>Spring Cloud Gateway"]
        KC["Keycloak<br/>Authentification · rôles"]
        EUR["Eureka Server<br/>Service Discovery"]
        CFG["Config Server<br/>Configuration centralisée"]
        subgraph SERVICES["MICROSERVICES SPRING BOOT"]
            direction LR
            MS1["MS1<br/>Fire Reporting & Monitoring<br/>Étudiant 1"]
            MS2["MS2<br/>Volunteer & Intervention<br/>Étudiant 2"]
            MS3["MS3<br/>Forest & Risk Assessment<br/>Étudiant 3"]
            MS5["MS5<br/>Notification & Event Management<br/>Responsabilité partagée"]
        end
        DB1[("DB1 · H2<br/>fire_db")]
        DB2[("DB2 · H2<br/>volunteer_db")]
        DB3[("DB3 · H2<br/>forest_db")]
        DB5[("DB5 · MongoDB ou PostgreSQL<br/>notification_db")]
        MQ[("RabbitMQ<br/>Message Broker")]
        EXT["Fournisseur externe<br/>Email / SMS"]
    end
    USERS --> FE
    FE -->|"HTTP / REST"| GW
    KC -.->|"Authentification et rôles"| GW
    GW --> MS1
    GW --> MS2
    GW --> MS3
    GW --> MS5
    EUR -.-> MS1
    EUR -.-> MS2
    EUR -.-> MS3
    EUR -.-> MS5
    CFG -.-> GW
    CFG -.-> MS1
    CFG -.-> MS2
    CFG -.-> MS3
    CFG -.-> MS5
    MS1 --> DB1
    MS2 --> DB2
    MS3 --> DB3
    MS5 --> DB5
    MS1 <-->|"REST / OpenFeign"| MS3
    MS2 -->|"REST / OpenFeign : vérifier fireReportId"| MS1
    MS1 -->|"Événements métier"| MQ
    MS2 -->|"Événements métier"| MQ
    MS3 -->|"Événements métier"| MQ
    MQ -->|"Consommation asynchrone"| MS5
    MS5 --> EXT
```

Le diagramme n'affiche pas de protocole de connexion spécifique entre Angular et Keycloak. Les paramètres exacts de sécurité doivent être fixés dans la configuration technique.

---

## 5. Cinq diagrammes de classes Mermaid

Les quatre premiers décrivent les modèles métier des microservices retenus. Le cinquième représente le contrat d'événement partagé, pas un service supplémentaire ni une base partagée.

### 5.1 MS1 — Fire Reporting
```mermaid
classDiagram
    class FireReport {
      +Long id
      +String title
      +String description
      +LocalDateTime reportedAt
      +FireStatus status
      +String reporterId
    }
    class FireLocation {
      +Long id
      +Double latitude
      +Double longitude
      +String address
    }
    class FireImage {
      +Long id
      +String imageUrl
      +LocalDateTime uploadedAt
    }
    class FireStatusHistory {
      +Long id
      +FireStatus oldStatus
      +FireStatus newStatus
      +LocalDateTime changedAt
      +String changedBy
    }
    class FireStatus {
      <<enumeration>>
      REPORTED
      VERIFIED
      IN_PROGRESS
      CONTROLLED
      CLOSED
    }
    FireReport "1" *-- "1" FireLocation
    FireReport "1" *-- "0..*" FireImage
    FireReport "1" *-- "0..*" FireStatusHistory
    FireReport --> FireStatus
```

### 5.2 MS2 — Volunteer & Intervention
```mermaid
classDiagram
    class Volunteer {
      +Long id
      +String firstName
      +String lastName
      +String email
      +String phone
      +VolunteerStatus status
    }
    class Skill {
      +Long id
      +String name
      +String description
    }
    class Team {
      +Long id
      +String name
      +String specialization
    }
    class TeamMember {
      +Long id
      +Long volunteerId
      +LocalDate joinedAt
      +String role
    }
    class Intervention {
      +Long id
      +Long fireReportId
      +Long teamId
      +LocalDateTime startDate
      +LocalDateTime endDate
      +InterventionStatus status
    }
    class VolunteerStatus {
      <<enumeration>>
      AVAILABLE
      UNAVAILABLE
      ON_MISSION
    }
    class InterventionStatus {
      <<enumeration>>
      PLANNED
      ASSIGNED
      IN_PROGRESS
      COMPLETED
      CANCELLED
    }
    Volunteer "*" -- "*" Skill
    Volunteer "1" -- "0..*" TeamMember
    Team "1" -- "1..*" TeamMember
    Team "1" -- "0..*" Intervention
    Volunteer --> VolunteerStatus
    Intervention --> InterventionStatus
```

### 5.3 MS3 — Forest & Risk
```mermaid
classDiagram
    class Forest {
      +Long id
      +String name
      +String region
      +Double area
      +String forestType
    }
    class ForestZone {
      +Long id
      +String name
      +Double latitude
      +Double longitude
      +Double area
      +String riskCategory
    }
    class Vegetation {
      +Long id
      +String type
      +Double density
      +String description
    }
    class EnvironmentalData {
      +Long id
      +Double temperature
      +Double humidity
      +Double windSpeed
      +LocalDateTime recordedAt
    }
    class RiskAssessment {
      +Long id
      +Double riskScore
      +RiskLevel riskLevel
      +LocalDateTime assessedAt
    }
    class RiskLevel {
      <<enumeration>>
      LOW
      MEDIUM
      HIGH
      CRITICAL
    }
    Forest "1" *-- "1..*" ForestZone
    ForestZone "1" *-- "0..*" Vegetation
    ForestZone "1" *-- "0..*" EnvironmentalData
    ForestZone "1" *-- "0..*" RiskAssessment
    RiskAssessment --> RiskLevel
```

### 5.4 MS5 — Notification
```mermaid
classDiagram
    class Notification {
      +String id
      +String eventId
      +String eventType
      +String title
      +String message
      +NotificationChannel channel
      +NotificationStatus status
      +LocalDateTime createdAt
    }
    class NotificationRecipient {
      +String id
      +String userId
      +String email
      +String phone
    }
    class NotificationHistory {
      +String id
      +String notificationId
      +String deliveryStatus
      +LocalDateTime attemptedAt
      +String errorMessage
    }
    class NotificationChannel {
      <<enumeration>>
      EMAIL
      SMS
    }
    class NotificationStatus {
      <<enumeration>>
      PENDING
      SENT
      FAILED
    }
    Notification "1" *-- "1..*" NotificationRecipient
    Notification "1" *-- "0..*" NotificationHistory
    Notification --> NotificationChannel
    Notification --> NotificationStatus
```

### 5.5 Modèle partagé — Event Contract
```mermaid
classDiagram
    class DomainEvent {
      +UUID eventId
      +String eventType
      +Integer eventVersion
      +Instant occurredAt
      +String producer
      +String correlationId
      +JsonNode payload
    }
    class FireReportedPayload {
      +Long fireReportId
      +String title
      +Double latitude
      +Double longitude
      +String status
    }
    class FireStatusChangedPayload {
      +Long fireReportId
      +String oldStatus
      +String newStatus
    }
    class VolunteerAssignedPayload {
      +Long interventionId
      +Long fireReportId
      +Long teamId
    }
    class InterventionCompletedPayload {
      +Long interventionId
      +Long fireReportId
      +Instant completedAt
    }
    class HighRiskDetectedPayload {
      +Long forestZoneId
      +Double riskScore
      +String riskLevel
    }
    class EventConsumerRecord {
      +String eventId
      +Instant consumedAt
      +String consumer
      +String processingStatus
    }
    DomainEvent --> FireReportedPayload : payload schema
    DomainEvent --> FireStatusChangedPayload : payload schema
    DomainEvent --> VolunteerAssignedPayload : payload schema
    DomainEvent --> InterventionCompletedPayload : payload schema
    DomainEvent --> HighRiskDetectedPayload : payload schema
    DomainEvent "1" --> "0..1" EventConsumerRecord : idempotency
```

---

## 6. Endpoints REST

Les routes sont les contrats initiaux proposés. Les DTO, pagination, rôles d'accès et erreurs doivent être détaillés dans les spécifications OpenAPI.

### MS1
| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/fires` | Créer un signalement |
| GET | `/api/fires` | Lister/rechercher |
| GET | `/api/fires/{id}` | Consulter |
| PUT | `/api/fires/{id}` | Modifier les champs autorisés |
| PATCH | `/api/fires/{id}/status` | Changer le statut |
| GET | `/api/fires/{id}/history` | Historique |

### MS2
| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/volunteers` | Inscrire un volontaire |
| GET | `/api/volunteers` | Lister/rechercher |
| GET | `/api/volunteers/{id}` | Consulter |
| PUT | `/api/volunteers/{id}` | Modifier |
| POST | `/api/teams` | Créer une équipe |
| GET | `/api/teams/{id}` | Consulter une équipe |
| POST | `/api/interventions` | Créer une intervention |
| PUT | `/api/interventions/{id}/assign` | Affecter une équipe |
| PATCH | `/api/interventions/{id}/status` | Changer le statut |

### MS3
| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/forests` | Créer une forêt |
| GET | `/api/forests` | Lister |
| GET | `/api/forests/{id}` | Consulter |
| POST | `/api/zones` | Créer une zone |
| GET | `/api/zones/{id}` | Consulter |
| POST | `/api/environmental-data` | Enregistrer une observation |
| POST | `/api/risk-assessments` | Calculer/enregistrer une évaluation |
| GET | `/api/zones/{id}/risk` | Dernier risque |

### MS5
| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/api/notifications` | Lister les notifications |
| GET | `/api/notifications/{id}` | Consulter |
| GET | `/api/notifications/history` | Historique de livraison |
| POST | `/api/notifications/test` | Test protégé |

Aucun endpoint public ne doit permettre l'envoi arbitraire de messages à n'importe quelle adresse.

---

## 7. Contrats OpenFeign

| Appelant | Cible | Objectif | Échec |
|---|---|---|---|
| MS1 | MS3 | Lire les informations d'une zone forestière | Timeout/erreur contrôlée si validation requise |
| MS2 | MS1 | Vérifier existence/état d'un signalement | Ne pas créer une intervention sur un signalement non vérifié |

Routes internes proposées :
- MS3 : `GET /internal/zones/{zoneId}` — retourne l'identifiant, le nom, la localisation et les informations nécessaires.
- MS1 : `GET /internal/fires/{fireReportId}/existence` — retourne l'existence et les informations minimales nécessaires à MS2.

Règles : DTO dédiés, timeouts de connexion/lecture, pas de retries illimités, pas d'accès repository/base à distance, découverte via Eureka lorsque configurée.

---

## 8. Contrats RabbitMQ

| Événement | Producteur | Déclencheur |
|---|---|---|
| `FIRE_REPORTED` | MS1 | Signalement enregistré |
| `FIRE_STATUS_CHANGED` | MS1 | Changement de statut persisté |
| `VOLUNTEER_ASSIGNED` | MS2 | Affectation persistée |
| `INTERVENTION_COMPLETED` | MS2 | Intervention terminée et persistée |
| `HIGH_RISK_DETECTED` | MS3 | Évaluation HIGH/CRITICAL persistée |

### Enveloppe commune
```json
{
  "eventId": "uuid",
  "eventType": "FIRE_REPORTED",
  "eventVersion": 1,
  "occurredAt": "2026-12-11T12:00:00Z",
  "producer": "ms1-fire-reporting",
  "correlationId": "workflow-id",
  "payload": {
    "fireReportId": 123,
    "title": "Forest fire report",
    "latitude": 36.0,
    "longitude": 10.0,
    "status": "REPORTED"
  }
}
```

### Topologie initiale
- Topic exchange : `forest.events`
- Queues : `notification.fire`, `notification.volunteer`, `notification.risk`
- Routing keys : `fire.reported`, `fire.status.changed`, `volunteer.assigned`, `intervention.completed`, `risk.high`
- Dead-letter exchange : `forest.events.dlx`
- Dead-letter queue : `notification.dlq`

Publier après validation et persistance ; messages persistants et files durables ; idempotence par `eventId` ; ACK après traitement réussi ; retries bornés puis DLQ ; aucun secret dans les événements ; versionner les changements incompatibles. L'équipe doit décider si Transactional Outbox est inclus ; sinon documenter la limite de publication après commit.

---

## 9. Structure complète Backend / Frontend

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
│   │   └── src/main/java/com/project/volunteer/ [même structure en couches]
│   ├── ms3-forest-risk/
│   │   └── src/main/java/com/project/forest/ [même structure en couches]
│   ├── ms5-notification/
│   │   └── src/main/java/com/project/notification/
│   │       ├── controller/
│   │       ├── service/
│   │       ├── repository/
│   │       ├── document/ ou entity/
│   │       ├── dto/
│   │       ├── consumer/
│   │       ├── messaging/
│   │       ├── provider/
│   │       ├── config/
│   │       └── exception/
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
│           └── notifications/
└── Documentation/
```

Ne pas créer des packages vides dans les projets applicatifs simplement pour reproduire l'arborescence. Ajouter les packages lorsqu'ils sont utilisés.

---

## 10. Technologies et règles de développement

### Backend
Java, Spring Boot, Maven, Spring Web, Spring Data JPA, Jakarta Validation, Spring Cloud Gateway, Eureka, Config Server, OpenFeign, Spring AMQP, RabbitMQ, Spring Security et Keycloak. H2 pour MS1/MS2/MS3 ; une seule base choisie pour MS5.

### Frontend
Angular, TypeScript, Router, HttpClient, Reactive Forms, guards et interceptors. Le frontend appelle la Gateway, jamais les ports internes des microservices en intégration normale.

### Infrastructure
Docker, Docker Compose, RabbitMQ Management UI en développement, Keycloak, Eureka, Config Server et variables d'environnement.

### Règles non négociables
1. Une base par microservice ; pas de tables métier partagées.
2. Pas de relation JPA entre entités de services différents.
3. Relations externes représentées par des identifiants.
4. Contrôleurs minces ; logique métier dans les services.
5. DTO request/response ; ne pas exposer les entités.
6. Injection par constructeur.
7. Validation côté serveur.
8. Transactions pour les opérations multi-étapes.
9. Réponses d'erreur cohérentes.
10. Secrets uniquement dans l'environnement, jamais dans Git.
11. Changements d'API/événements/modèles revus par l'équipe.
12. Fixer les versions compatibles et les consigner dans les décisions.

---

## 11. Instructions pour les assistants IA

Ces règles s'appliquent à tout assistant de code.

### Avant de coder
1. Lire `PROJECT.md` et le guide individuel concerné.
2. Inspecter le dépôt, la branche, les modules et les dépendances.
3. Confirmer le module demandé.
4. Ne pas supposer qu'une fonctionnalité manque avant inspection.
5. Ne pas modifier le service d'un autre étudiant sans autorisation.
6. En cas de conflit entre code et contrat, expliquer et demander une décision avant une refonte.

### Limites strictes
- Ne pas recréer MS4.
- MS5 reste collectif.
- Ne pas déplacer la logique métier dans la Gateway.
- Ne pas envoyer de notifications depuis MS1/MS2/MS3.
- Ne pas implémenter la persistance des signalements dans MS2/MS3/MS5.
- Ne pas implémenter les volontaires dans MS1/MS3/MS5.
- Ne pas implémenter les forêts/risques dans MS1/MS2/MS5.
- Ne jamais lire directement la base d'un autre service.
- Ne pas inventer d'endpoint, événement, champ ou dépendance en contradiction avec ce document.
- Proposer les changements d'architecture avant de les appliquer.

### Qualité
Respecter Controller → Service → Repository ; ajouter tests unitaires et d'intégration pertinents ; traiter les erreurs ; documenter les décisions ; exécuter build et tests avant de déclarer le travail terminé.

### Rapport obligatoire après chaque tâche IA
Lister fichiers créés/modifiés, fonctionnalités, endpoints/événements, tests réellement exécutés, commandes de lancement, hypothèses/limites et décisions en attente. Ne jamais affirmer que des tests passent s'ils n'ont pas été exécutés.

---

## 12. Planning

| Phase | Travail | Résultat |
|---|---|---|
| 1 — Cadrage | Répartition, modèles, contrats, versions | Conception approuvée |
| 2 — Initialisation | Projets Spring Boot, Angular, dépôt Git | Squelette initial |
| 3 — Infrastructure | Config Server, Eureka, Gateway, Keycloak, Docker, RabbitMQ | Infrastructure locale |
| 4 — Services individuels | MS1, MS2, MS3 | APIs et bases autonomes |
| 5 — MS5 collectif | Contrats, producers, consumers, persistance, provider | Notifications événementielles |
| 6 — Frontend | Authentification, navigation et fonctionnalités | Parcours utilisateur |
| 7 — Intégration | OpenFeign, RabbitMQ, tests end-to-end | Démonstration complète |
| 8 — Validation | Documentation, présentation, revue | Livrables prêts |

Validation 1 est une étape de conception et d'initialisation ; elle ne signifie pas que toute la logique métier doit être terminée. Confirmer les exigences exactes avec l'enseignant.

---

## 13. Git et collaboration

- Dépôt GitHub public ; ajouter l'enseignant comme collaborateur si demandé.
- `main` reste stable.
- Une branche par tâche : `feature/`, `fix/`, `docs/`, `test/`, `chore/`.
- Pull Request avant fusion.
- Revue par un autre membre pour les contrats partagés.
- Commits réguliers des trois étudiants et tableau de tâches visible.
- Ne jamais pousser `.env`, tokens, mots de passe, certificats privés ou données personnelles.
- Ignorer `node_modules/`, `target/`, `.angular/`, `dist/` et fichiers IDE.

---

## 14. Tests et checklist de validation

### Tests par service
- Tests unitaires métier et transitions d'état.
- Tests de validation DTO.
- Tests repository/persistance.
- Tests API et codes HTTP.
- Tests OpenFeign : succès, timeout, indisponibilité.
- Tests événements : publication, payload invalide, doublon, échec consommateur.
- Tests MS5 : provider réussi, échec temporaire, retry, DLQ et idempotence.

### Checklist équipe
- [ ] MS1/MS2/MS3 attribués aux étudiants 1/2/3.
- [ ] MS5 explicitement partagé.
- [ ] MS4 absent du périmètre.
- [ ] Une base indépendante par microservice.
- [ ] Aucun accès direct à la base d'un autre service.
- [ ] Contrats OpenFeign documentés et testés.
- [ ] Événements et routing keys cohérents.
- [ ] Consommateur MS5 idempotent.
- [ ] Retries bornés et DLQ configurés.
- [ ] Base MS5 choisie.
- [ ] Formule et seuils de risque documentés.
- [ ] Source des données environnementales documentée.
- [ ] Fournisseur email sandbox ; SMS optionnel si indisponible.
- [ ] Secrets absents du dépôt.
- [ ] README, diagrammes et guides IA à jour.
- [ ] Tests exécutés et résultats consignés.
- [ ] Commits des trois étudiants visibles.
- [ ] Présentation et tableau de tâches prêts.

---

## 15. Décisions techniques à prendre

1. Versions compatibles Java, Spring Boot, Spring Cloud, Angular et Node.
2. MongoDB ou PostgreSQL pour MS5.
3. Mode H2 (mémoire ou fichier).
4. Formule, échelle et seuils du risque.
5. Source des données environnementales : saisie, simulation ou fournisseur réel.
6. Fournisseur email et identifiants sandbox ; SMS facultatif.
7. Stockage des images ; MS1 conserve leurs références/URLs.
8. Méthode autorisée d'obtention des contacts par MS5.
9. Inclusion ou non du Transactional Outbox.
10. Ports, noms de services, profils et secrets locaux.

Consigner chaque décision dans `Documentation/Technical-Documentation/decisions.md`.
