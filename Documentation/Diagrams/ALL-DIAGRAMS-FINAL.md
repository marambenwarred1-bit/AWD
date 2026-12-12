# Architecture globale — visuel fourni

![Architecture globale du projet](architecture-globale.webp)

Cette image est le visuel d'architecture globale fourni par l'équipe. Elle est conservée telle quelle dans le dépôt, en complément des diagrammes Mermaid éditables ci-dessous.

---

# Forest Fire Management & Volunteer Coordination
# Diagrammes de conception — Version corrigée

> **Version :** architecture à 4 microservices (MS1, MS2, MS3 et MS5)  
> **Équipe :** 3 étudiants  
> **Statut :** conception / préparation de Validation 1  
> **Format :** Mermaid — compatible avec GitHub, GitLab et VS Code (extension Mermaid).

---

## 0. Répartition officielle retenue pour cette version

| ID | Microservice | Responsable | Base de données |
|---|---|---|---|
| MS1 | Fire Reporting & Monitoring | Étudiant 1 | H2 — DB1 |
| MS2 | Volunteer & Intervention Management | Étudiant 2 | H2 — DB2 |
| MS3 | Forest Management & Risk Assessment | Étudiant 3 | H2 — DB3 |
| MS5 | Notification & Event Management | **Responsabilité partagée — les 3 étudiants** | DB5 — MongoDB ou PostgreSQL, à choisir |

**Périmètre de cette version : MS4 est retiré.** Il ne figure donc ni dans l’architecture, ni dans les diagrammes de classes, ni dans les interactions, ni dans les séquences, ni dans les endpoints ci-dessous. Les fonctions de gestion d’équipement, de véhicules, de stock et de maintenance ne font pas partie du périmètre représenté.

MS5 reste le microservice technique avancé commun. La répartition proposée pour sa contribution est :
- Étudiant 1 : publication des événements depuis MS1 et tests des contrats d’événements.
- Étudiant 2 : topologie RabbitMQ, tests d’intégration des consommateurs et coordination du workflow de notification.
- Étudiant 3 : modèle de persistance, API d’historique et suivi des statuts de livraison.
- Tous : validation des contrats, configuration Docker, gestion des erreurs et tests de bout en bout.

Ces contributions ne changent pas la propriété collective de MS5.

---

# 1. Architecture globale

Le diagramme ci-dessous conserve le Frontend Angular, l’API Gateway, Keycloak, Eureka, le Docker Host, les quatre microservices retenus et leurs bases de données. Les échanges d'authentification ne sont pas détaillés dans ce diagramme.

```mermaid
flowchart TB
    ACTORS["Citoyens · Volontaires · Gestionnaires · Administrateurs"]
    FE["Frontend Angular"]

    subgraph HOST["DOCKER HOST — Infrastructure commune"]
        direction TB

        KC["Keycloak<br/>Authentification · rôles"]
        GW["API Gateway<br/>Spring Cloud Gateway"]
        EUR["Eureka Server<br/>Service Discovery"]
        CFG["Config Server<br/>Configuration centralisée"]

        subgraph SERVICES["MICROSERVICES SPRING BOOT"]
            direction LR
            MS1["MS1<br/>Fire Reporting<br/>& Monitoring<br/><b>Étudiant 1</b>"]
            MS2["MS2<br/>Volunteer &<br/>Intervention<br/><b>Étudiant 2</b>"]
            MS3["MS3<br/>Forest & Risk<br/>Assessment<br/><b>Étudiant 3</b>"]
            MS5["MS5<br/>Notification &<br/>Event Management<br/><b>Partagé — équipe</b>"]
        end

        subgraph DATABASES["BASES DE DONNÉES — une base par microservice"]
            direction LR
            DB1[("DB1<br/>H2<br/>fire_db")]
            DB2[("DB2<br/>H2<br/>volunteer_db")]
            DB3[("DB3<br/>H2<br/>forest_db")]
            DB5[("DB5<br/>MongoDB ou PostgreSQL<br/>notification_db")]
        end

        MQ[("RabbitMQ<br/>Message Broker")]
        EXT["Fournisseur externe<br/>Email / SMS"]
    end

    ACTORS --> FE
    FE -->|"HTTP / REST"| GW
    KC -. "Authentification et rôles" .-> GW

    GW --> MS1
    GW --> MS2
    GW --> MS3
    GW --> MS5

    EUR -. "Enregistrement / découverte" .-> MS1
    EUR -.-> MS2
    EUR -.-> MS3
    EUR -.-> MS5

    MS1 --> DB1
    MS2 --> DB2
    MS3 --> DB3
    MS5 --> DB5

    MS1 <-->|"REST / OpenFeign"| MS3
    MS2 -->|"REST / OpenFeign : vérifier le signalement"| MS1

    MS1 -->|"Événements métier"| MQ
    MS2 -->|"Événements métier"| MQ
    MS3 -->|"Événements métier"| MQ
    MQ -->|"Consommation asynchrone"| MS5
    MS5 -->|"Envoi"| EXT
```

### Lecture de l’architecture

1. Les utilisateurs accèdent à l’application Angular.
2. Le Frontend envoie les requêtes REST à l’API Gateway.
3. Keycloak centralise l’authentification et les rôles ; il n’y a pas de gestion de mots de passe indépendante dans les microservices.
4. Eureka assure l’enregistrement et la découverte des microservices.
5. Chaque microservice possède et contrôle sa propre base de données.
6. OpenFeign/REST est utilisé lorsqu’un service a besoin d’une réponse immédiate.
7. RabbitMQ transporte les événements métier vers MS5.
8. MS5 crée les notifications et utilise un fournisseur externe Email/SMS.

**Décision à prendre avant l’implémentation :** choisir MongoDB ou PostgreSQL pour DB5. Le projet doit utiliser une seule technologie pour la base de MS5, et non les deux en parallèle.

---

# 2. Étudiant 1 — MS1 : Fire Reporting & Monitoring

**Base :** H2 (`fire_db`)  
**Package indicatif :** `com.project.fire`

## 2.1 Diagramme de classes

```mermaid
classDiagram
    direction TB

    class FireReport {
        +Long id
        +String title
        +String description
        +LocalDateTime reportedAt
        +FireStatus status
        +String reporterId
        +createReport()
        +updateReport()
        +changeStatus()
    }

    class FireLocation {
        +Long id
        +Double latitude
        +Double longitude
        +String address
        +validateCoordinates()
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

    FireReport "1" *-- "1" FireLocation : localisation
    FireReport "1" *-- "0..*" FireImage : pièces jointes
    FireReport "1" *-- "0..*" FireStatusHistory : historique
    FireReport --> FireStatus : statut
```

## 2.2 Responsabilités de l’étudiant 1

- Concevoir le modèle de signalement et le schéma H2 de MS1.
- Créer, consulter et modifier les signalements.
- Valider les champs obligatoires et les coordonnées GPS.
- Gérer les métadonnées ou URL des images associées.
- Gérer le cycle de vie des statuts et conserver l’historique.
- Appeler MS3 pour récupérer le contexte d’une zone forestière lorsque nécessaire.
- Publier `FIRE_REPORTED` après l’enregistrement réussi.
- Publier `FIRE_STATUS_CHANGED` après un changement de statut valide.
- Développer les tests unitaires et documenter l’API de MS1.

## 2.3 API REST proposée

| Méthode | Endpoint | Fonction | Succès |
|---|---|---|---:|
| POST | `/api/fires` | Créer un signalement | 201 |
| GET | `/api/fires` | Lister / rechercher les signalements | 200 |
| GET | `/api/fires/{id}` | Consulter un signalement | 200 |
| PUT | `/api/fires/{id}` | Modifier les champs autorisés | 200 |
| PATCH | `/api/fires/{id}/status` | Changer le statut | 200 |
| GET | `/api/fires/{id}/history` | Consulter l’historique | 200 |

## 2.4 Séquence — déclaration d’un incendie

```mermaid
sequenceDiagram
    autonumber
    actor Citizen as Citoyen / Reporter
    participant FE as Angular
    participant GW as API Gateway
    participant F as MS1 Fire Reporting
    participant R as MS3 Forest & Risk
    participant DB as H2 fire_db
    participant MQ as RabbitMQ
    participant N as MS5 Notification

    Citizen->>FE: Remplir le formulaire de signalement
    FE->>GW: POST /api/fires
    GW->>F: Transmettre la requête
    F->>R: Consulter la zone (OpenFeign)
    R-->>F: Informations de zone
    F->>F: Valider les données
    F->>DB: Enregistrer FireReport et dépendances
    DB-->>F: Enregistrement confirmé
    F->>MQ: Publier FIRE_REPORTED
    F-->>FE: 201 Created
    FE-->>Citizen: Afficher la confirmation
    MQ-->>N: Livrer FIRE_REPORTED
    N->>N: Créer et traiter la notification
```

**Règles de conception :**
- MS1 reste propriétaire de `FireReport`, `FireLocation`, `FireImage` et `FireStatusHistory`.
- MS1 ne lit jamais directement la base de MS3.
- Si la validation de zone est obligatoire et que MS3 est indisponible, MS1 renvoie une erreur contrôlée au lieu de confirmer une validation non effectuée.
- L’envoi de notification ne doit pas être une condition de réussite du signalement.
- Stocker une URL ou une référence d’image ; décider séparément où les fichiers image sont conservés.

---

# 3. Étudiant 2 — MS2 : Volunteer & Intervention Management

**Base :** H2 (`volunteer_db`)  
**Package indicatif :** `com.project.volunteer`

## 3.1 Diagramme de classes

```mermaid
classDiagram
    direction TB

    class Volunteer {
        +Long id
        +String firstName
        +String lastName
        +String email
        +String phone
        +VolunteerStatus status
        +updateAvailability()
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
        +addMember()
        +removeMember()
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
        +assignTeam()
        +changeStatus()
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

    Volunteer "*" -- "*" Skill : compétences
    Volunteer "1" -- "0..*" TeamMember : adhésions
    Team "1" -- "1..*" TeamMember : membres
    Team "1" -- "0..*" Intervention : interventions
    Volunteer --> VolunteerStatus
    Intervention --> InterventionStatus
```

## 3.2 Responsabilités de l’étudiant 2

- Concevoir le modèle des volontaires et le schéma H2 de MS2.
- Gérer les profils, compétences et disponibilités.
- Créer les équipes et gérer leurs membres.
- Créer les interventions et suivre leur cycle de vie.
- Associer une intervention à un `fireReportId` appartenant à MS1.
- Vérifier auprès de MS1 qu’un signalement existe avant de créer une intervention qui lui est liée.
- Publier `VOLUNTEER_ASSIGNED` après l’enregistrement réussi d’une affectation.
- Publier `INTERVENTION_COMPLETED` après la clôture réussie d’une intervention.
- Développer les tests unitaires et documenter l’API de MS2.

**Limite importante :** MS2 ne gère pas le signalement lui-même. Il conserve seulement son identifiant externe `fireReportId`. MS2 ne gère pas non plus d’équipement ou de stock dans cette version du périmètre.

## 3.3 API REST proposée

| Méthode | Endpoint | Fonction | Succès |
|---|---|---|---:|
| POST | `/api/volunteers` | Inscrire un volontaire | 201 |
| GET | `/api/volunteers` | Lister / rechercher les volontaires | 200 |
| GET | `/api/volunteers/{id}` | Consulter un volontaire | 200 |
| PUT | `/api/volunteers/{id}` | Modifier un volontaire | 200 |
| POST | `/api/teams` | Créer une équipe | 201 |
| GET | `/api/teams/{id}` | Consulter une équipe | 200 |
| POST | `/api/interventions` | Créer une intervention | 201 |
| PUT | `/api/interventions/{id}/assign` | Affecter une équipe | 200 |
| PATCH | `/api/interventions/{id}/status` | Changer le statut | 200 |

## 3.4 Séquence — affectation d’une équipe

```mermaid
sequenceDiagram
    autonumber
    actor Coordinator as Coordinateur
    participant FE as Angular
    participant GW as API Gateway
    participant V as MS2 Volunteer
    participant F as MS1 Fire Reporting
    participant DB as H2 volunteer_db
    participant MQ as RabbitMQ
    participant N as MS5 Notification

    Coordinator->>FE: Choisir le signalement et l’équipe
    FE->>GW: POST /api/interventions
    GW->>V: Transmettre la demande
    V->>F: Vérifier fireReportId (OpenFeign)
    F-->>V: Signalement trouvé et informations utiles
    V->>V: Vérifier disponibilité et règles d'équipe
    V->>DB: Enregistrer l'intervention / affectation
    DB-->>V: Enregistrement confirmé
    V->>MQ: Publier VOLUNTEER_ASSIGNED
    V-->>FE: 201 Created
    FE-->>Coordinator: Afficher l'affectation
    MQ-->>N: Livrer VOLUNTEER_ASSIGNED
    N->>N: Traiter la notification
```

**Règles de conception :**
- MS2 ne crée pas d’intervention liée à un signalement inexistant ou non vérifié.
- Les identifiants distants sont des valeurs simples (`fireReportId`), pas des relations JPA inter-microservices.
- Les changements de disponibilité et les affectations doivent être validés côté serveur.
- La notification est asynchrone et ne doit pas annuler une affectation déjà enregistrée.

---

# 4. Étudiant 3 — MS3 : Forest Management & Risk Assessment

**Base :** H2 (`forest_db`)  
**Package indicatif :** `com.project.forest`

## 4.1 Diagramme de classes

```mermaid
classDiagram
    direction TB

    class Forest {
        +Long id
        +String name
        +String region
        +Double area
        +String forestType
        +addZone()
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
        +calculateScore()
    }

    class RiskLevel {
        <<enumeration>>
        LOW
        MEDIUM
        HIGH
        CRITICAL
    }

    Forest "1" *-- "1..*" ForestZone : zones
    ForestZone "1" *-- "0..*" Vegetation : végétation
    ForestZone "1" *-- "0..*" EnvironmentalData : observations
    ForestZone "1" *-- "0..*" RiskAssessment : évaluations
    RiskAssessment --> RiskLevel : niveau
```

## 4.2 Responsabilités de l’étudiant 3

- Concevoir le modèle des forêts et zones forestières ainsi que le schéma H2 de MS3.
- Gérer les caractéristiques des forêts et de leurs zones.
- Gérer les caractéristiques de végétation.
- Enregistrer les observations environnementales.
- Calculer, stocker et historiser les évaluations de risque.
- Exposer à MS1 les informations nécessaires sur une zone forestière.
- Publier `HIGH_RISK_DETECTED` lorsqu’une évaluation enregistrée atteint un niveau HIGH ou CRITICAL.
- Développer les tests unitaires et documenter l’API de MS3.

**Limite importante :** la formule et les seuils du score de risque doivent être explicitement définis, documentés et testables. Ne pas présenter une formule pédagogique comme un indice scientifique officiel sans méthode validée et source de données appropriée. Les données météo/environnementales peuvent être saisies manuellement, simulées pour la démonstration ou fournies par un fournisseur réel ; ne pas prétendre utiliser des capteurs temps réel s’ils ne sont pas intégrés.

## 4.3 API REST proposée

| Méthode | Endpoint | Fonction | Succès |
|---|---|---|---:|
| POST | `/api/forests` | Créer une forêt | 201 |
| GET | `/api/forests` | Lister les forêts | 200 |
| GET | `/api/forests/{id}` | Consulter une forêt | 200 |
| POST | `/api/zones` | Créer une zone | 201 |
| GET | `/api/zones/{id}` | Consulter une zone | 200 |
| POST | `/api/environmental-data` | Enregistrer une observation | 201 |
| POST | `/api/risk-assessments` | Calculer / enregistrer une évaluation | 201 |
| GET | `/api/zones/{id}/risk` | Consulter le dernier risque | 200 |

## 4.4 Séquence — détection d’un risque élevé

```mermaid
sequenceDiagram
    autonumber
    actor Manager as Gestionnaire forestier
    participant FE as Angular
    participant GW as API Gateway
    participant R as MS3 Forest & Risk
    participant DB as H2 forest_db
    participant MQ as RabbitMQ
    participant N as MS5 Notification

    Manager->>FE: Saisir les données environnementales
    FE->>GW: POST /api/environmental-data
    GW->>R: Transmettre les observations
    R->>R: Valider les valeurs
    R->>DB: Enregistrer EnvironmentalData
    DB-->>R: Enregistrement confirmé
    R->>R: Calculer le score et le niveau de risque
    R->>DB: Enregistrer RiskAssessment
    DB-->>R: Évaluation persistée
    alt Niveau HIGH ou CRITICAL
        R->>MQ: Publier HIGH_RISK_DETECTED
        MQ-->>N: Livrer l'événement
        N->>N: Créer et traiter l'alerte
    else Niveau LOW ou MEDIUM
        R->>R: Aucun événement d'alerte élevé
    end
    R-->>FE: 201 Created
    FE-->>Manager: Afficher l'évaluation
```

---

# 5. MS5 — Notification & Event Management (responsabilité partagée)

**Responsabilité :** les trois étudiants contribuent à MS5. Aucun étudiant n’en est le propriétaire individuel.  
**Base :** MongoDB ou PostgreSQL — choisir une seule option avant l’implémentation.  
**Package indicatif :** `com.project.notification`

## 5.1 Diagramme de classes

```mermaid
classDiagram
    direction TB

    class Notification {
        +String id
        +String eventId
        +String eventType
        +String title
        +String message
        +NotificationChannel channel
        +NotificationStatus status
        +LocalDateTime createdAt
        +markAsSent()
        +markAsFailed()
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

    Notification "1" *-- "1..*" NotificationRecipient : destinataires
    Notification "1" *-- "0..*" NotificationHistory : tentatives
    Notification --> NotificationChannel : canal
    Notification --> NotificationStatus : état
```

## 5.2 Responsabilités partagées

| Contribution | Étudiant | Résultat attendu |
|---|---|---|
| Intégration producteur MS1 | Étudiant 1 | Publication et tests de `FIRE_REPORTED`, `FIRE_STATUS_CHANGED` |
| Topologie RabbitMQ et tests consommateurs | Étudiant 2 | Exchanges, queues, bindings, tests d’intégration |
| Persistance et API d’historique | Étudiant 3 | Modèle Notification, historique, statuts de livraison |
| Revue et intégration finale | Tous | Contrats, Docker, erreurs, tests end-to-end |

Cette répartition indique des contributions au travail collectif ; elle ne crée pas trois propriétaires différents du même microservice.

## 5.3 Événements consommés

| Événement | Producteur | Déclencheur |
|---|---|---|
| `FIRE_REPORTED` | MS1 | Un nouveau signalement a été enregistré |
| `FIRE_STATUS_CHANGED` | MS1 | Le statut d’un signalement a changé avec succès |
| `VOLUNTEER_ASSIGNED` | MS2 | Une équipe / des volontaires ont été affectés |
| `INTERVENTION_COMPLETED` | MS2 | Une intervention est terminée |
| `HIGH_RISK_DETECTED` | MS3 | Une évaluation HIGH ou CRITICAL a été enregistrée |

## 5.4 API REST proposée

| Méthode | Endpoint | Fonction | Succès |
|---|---|---|---:|
| GET | `/api/notifications` | Lister les notifications | 200 |
| GET | `/api/notifications/{id}` | Consulter une notification | 200 |
| GET | `/api/notifications/history` | Consulter l’historique de livraison | 200 |
| POST | `/api/notifications/test` | Tester l’envoi (endpoint protégé) | 202 |

Ne pas exposer un endpoint public permettant à n’importe quel utilisateur d’envoyer un Email/SMS à un destinataire arbitraire.

## 5.5 Enveloppe JSON commune des événements

Tous les producteurs utilisent un format commun. Exemple de `FIRE_REPORTED` :

```json
{
  "eventId": "uuid",
  "eventType": "FIRE_REPORTED",
  "eventVersion": 1,
  "occurredAt": "2026-12-11T12:00:00Z",
  "producer": "ms1-fire-reporting",
  "correlationId": "request-or-workflow-id",
  "payload": {
    "fireReportId": 123,
    "title": "Forest fire report",
    "latitude": 36.0,
    "longitude": 10.0,
    "status": "REPORTED"
  }
}
```

Règles :
- `eventId` est unique et permet l’idempotence.
- Les dates sont au format ISO-8601 UTC.
- Le payload contient uniquement les informations utiles au consommateur.
- Aucun mot de passe, token ou secret ne doit apparaître dans un événement.
- Les événements sont versionnés si leur structure évolue de façon incompatible.
- MS5 ne lit jamais directement les bases de MS1, MS2 ou MS3.
- La stratégie d’obtention des coordonnées des destinataires doit être définie : snapshot minimal dans l’événement ou API profil autorisée. Pas d’accès direct à la base d’un autre service.

## 5.6 Topologie RabbitMQ proposée

```mermaid
flowchart LR
    subgraph PRODUCERS["Producteurs"]
        P1["MS1 Fire"]
        P2["MS2 Volunteer"]
        P3["MS3 Forest"]
    end

    EX[("Topic Exchange<br/>forest.events")]

    subgraph QUEUES["Queues durables"]
        Q1[["notification.fire"]]
        Q2[["notification.volunteer"]]
        Q3[["notification.risk"]]
    end

    C["MS5 Notification Consumer"]
    DB[("notification_db")]
    EMAIL["Email Provider"]
    SMS["SMS Provider (optionnel)"]
    DLX[("Dead Letter Exchange")]
    DLQ[["Dead Letter Queue"]]

    P1 --> EX
    P2 --> EX
    P3 --> EX

    EX --> Q1
    EX --> Q2
    EX --> Q3

    Q1 --> C
    Q2 --> C
    Q3 --> C

    C --> DB
    C --> EMAIL
    C -. "si fournisseur configuré" .-> SMS
    C -. "échec après retries" .-> DLX
    DLX --> DLQ
```

### Routage proposé

| Routing key | Producteur | Queue cible |
|---|---|---|
| `fire.reported` | MS1 | `notification.fire` |
| `fire.status.changed` | MS1 | `notification.fire` |
| `volunteer.assigned` | MS2 | `notification.volunteer` |
| `intervention.completed` | MS2 | `notification.volunteer` |
| `risk.high` | MS3 | `notification.risk` |

- Exchange : `forest.events`, type `topic`.
- Dead Letter Exchange : `forest.events.dlx`.
- Files durables et messages persistants.
- Accusé de réception après traitement réussi.
- Retries bornés ; ne pas réintroduire indéfiniment un message poison dans la file principale.
- Idempotence par `eventId` afin d’éviter les doubles notifications.
- Les SMS sont optionnels si aucun fournisseur ou identifiant de test n’est disponible.

## 5.7 Séquence — traitement d’une notification

```mermaid
sequenceDiagram
    autonumber
    participant P as Producteur MS1 / MS2 / MS3
    participant EX as RabbitMQ Exchange
    participant Q as Queue notification
    participant C as MS5 Consumer
    participant DB as notification_db
    participant Provider as Email / SMS Provider
    participant DLQ as Dead Letter Queue

    P->>EX: Publier événement métier
    EX->>Q: Router selon routing key
    Q->>C: Livrer message
    C->>C: Valider enveloppe et eventId
    C->>DB: Vérifier si eventId déjà traité
    alt Événement déjà traité
        DB-->>C: Déjà traité
        C-->>Q: ACK (pas de doublon)
    else Nouvel événement
        C->>DB: Créer Notification PENDING
        DB-->>C: Enregistrement confirmé
        C->>Provider: Envoyer Email / SMS
        alt Envoi réussi
            Provider-->>C: Confirmation
            C->>DB: Marquer SENT et enregistrer l'historique
            C-->>Q: ACK
        else Échec temporaire
            Provider-->>C: Erreur temporaire
            C->>C: Retry borné
            opt Limite de tentatives atteinte
                C->>DB: Marquer FAILED
                C-->>DLQ: Message non traitable
            end
        end
    end
```

---

# 6. Diagramme des communications inter-microservices

```mermaid
flowchart TB
    MS1["MS1 — Fire Reporting"]
    MS2["MS2 — Volunteer & Intervention"]
    MS3["MS3 — Forest & Risk"]
    MQ[("RabbitMQ")]
    MS5["MS5 — Notification"]

    MS1 <-->|"Synchrone : REST / OpenFeign<br/>informations de zone"| MS3
    MS2 -->|"Synchrone : REST / OpenFeign<br/>vérification du signalement"| MS1

    MS1 -->|"Asynchrone : FIRE_REPORTED<br/>FIRE_STATUS_CHANGED"| MQ
    MS2 -->|"Asynchrone : VOLUNTEER_ASSIGNED<br/>INTERVENTION_COMPLETED"| MQ
    MS3 -->|"Asynchrone : HIGH_RISK_DETECTED"| MQ

    MQ -->|"Consommation asynchrone"| MS5
```

| Interaction | Type | Raison |
|---|---|---|
| MS1 ↔ MS3 | Synchrone — OpenFeign | MS1 a besoin du contexte d’une zone forestière |
| MS2 → MS1 | Synchrone — OpenFeign | MS2 doit vérifier le signalement avant l’intervention |
| MS1 → MS5 via RabbitMQ | Asynchrone | Une notification ne doit pas bloquer la déclaration |
| MS2 → MS5 via RabbitMQ | Asynchrone | Une notification ne doit pas bloquer l’affectation |
| MS3 → MS5 via RabbitMQ | Asynchrone | Une alerte de risque est traitée sans couplage direct |

**Règle d’indépendance :** MS1, MS2 et MS3 ne doivent pas dépendre de la disponibilité de MS5 pour terminer leur opération métier principale.

---

# 7. Séquence globale — signalement, coordination et notification

Ce scénario montre le flux de bout en bout avec les seuls microservices inclus dans le périmètre corrigé.

```mermaid
sequenceDiagram
    autonumber
    actor Citizen as Citoyen
    actor Coordinator as Coordinateur
    participant FE as Angular
    participant GW as API Gateway
    participant F as MS1 Fire Reporting
    participant R as MS3 Forest & Risk
    participant V as MS2 Volunteer
    participant MQ as RabbitMQ
    participant N as MS5 Notification

    Citizen->>FE: Déclarer un incendie
    FE->>GW: POST /api/fires
    GW->>F: Créer signalement
    F->>R: Vérifier / récupérer zone (OpenFeign)
    R-->>F: Informations de zone
    F->>F: Valider et persister le signalement
    F->>MQ: FIRE_REPORTED
    F-->>FE: 201 Created
    MQ-->>N: Livrer FIRE_REPORTED
    N->>N: Créer notification et envoyer alerte

    Coordinator->>FE: Organiser une intervention
    FE->>GW: POST /api/interventions
    GW->>V: Créer intervention
    V->>F: Vérifier fireReportId (OpenFeign)
    F-->>V: Signalement existant
    V->>V: Vérifier disponibilités et règles d'équipe
    V->>V: Persister intervention / affectation
    V->>MQ: VOLUNTEER_ASSIGNED
    V-->>FE: 201 Created
    MQ-->>N: Livrer VOLUNTEER_ASSIGNED
    N->>N: Notifier les destinataires concernés
```

---

# 8. Structure recommandée des fichiers de diagrammes

```text
Documentation/
└── Diagrams/
    ├── 01-global-architecture.mmd
    ├── 02-ms1-fire-reporting-class.mmd
    ├── 03-ms1-fire-report-sequence.mmd
    ├── 04-ms2-volunteer-intervention-class.mmd
    ├── 05-ms2-volunteer-assignment-sequence.mmd
    ├── 06-ms3-forest-risk-class.mmd
    ├── 07-ms3-risk-detection-sequence.mmd
    ├── 08-ms5-notification-class.mmd
    ├── 09-ms5-rabbitmq-topology.mmd
    ├── 10-ms5-notification-sequence.mmd
    ├── 11-microservices-communication.mmd
    ├── 12-global-workflow-sequence.mmd
    └── ALL-DIAGRAMS-FINAL.md
```

Le fichier `ALL-DIAGRAMS-FINAL.md` est le document consolidé. Chaque bloc Mermaid peut être copié dans le fichier `.mmd` correspondant pour être versionné séparément.

---

# 9. Contrôles de cohérence avant validation

- [ ] MS1 est attribué uniquement à l’étudiant 1.
- [ ] MS2 est attribué uniquement à l’étudiant 2.
- [ ] MS3 est attribué uniquement à l’étudiant 3.
- [ ] MS5 est explicitement une responsabilité partagée entre les trois étudiants.
- [ ] MS4 est absent de tous les diagrammes et du périmètre de cette version.
- [ ] Chaque microservice représenté possède sa propre base de données.
- [ ] Aucun microservice ne lit directement la base d’un autre.
- [ ] Les relations entre services utilisent des identifiants externes et des API.
- [ ] Les appels synchrones et événements asynchrones sont distingués.
- [ ] Les noms d’événements sont identiques chez producteurs et consommateur.
- [ ] La base de MS5 est choisie (MongoDB ou PostgreSQL).
- [ ] Les destinataires et leurs coordonnées sont obtenus sans accès direct à la base d’un autre service.
- [ ] Les rôles Keycloak et les routes Gateway sont documentés.
- [ ] Les seuils du calcul de risque sont documentés et testables.
- [ ] Les diagrammes ont été relus par les trois étudiants et validés par l’enseignant.

---

## Note de conception

Ce document applique le périmètre corrigé demandé : MS1, MS2, MS3 et MS5 uniquement, avec MS5 en responsabilité partagée. Il s’appuie sur les domaines, les modèles initiaux, les interactions et les règles de conception du `PROJECT_GUIDE.md`, en retirant les dépendances à MS4. Les choix non arrêtés (notamment la base de MS5, la formule de risque et la stratégie de contact des destinataires) restent signalés comme décisions à prendre, et ne sont pas présentés comme des faits déjà validés.


---

# Cinquième diagramme de classes — Contrat commun des événements

Ce diagramme décrit le modèle d'intégration partagé entre les producteurs MS1/MS2/MS3 et le consommateur MS5. Il ne représente pas un microservice supplémentaire et ne crée pas de base de données partagée.

```mermaid
classDiagram
    direction TB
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
    DomainEvent "1" --> "0..1" EventConsumerRecord : idempotency
```

Les payloads sont des schémas transportés dans l'enveloppe `DomainEvent`, pas nécessairement des classes Java héritées. Chaque service reste propriétaire de ses données.


---

# Diagramme de classes global

Vue consolidée des modèles de MS1, MS2, MS3, MS5 et du contrat commun des événements. Les traits pleins sont des relations internes à un bloc (sauf `idempotence`, dans le contrat). Les flèches en pointillés sont des références logiques (OpenFeign) ou des événements (RabbitMQ) : elles ne créent ni relation JPA ni base partagée.

```mermaid
classDiagram
    direction TB

    namespace MS1_FireReporting {
        class FireReport {
            +Long id
            +String title
            +String description
            +LocalDateTime reportedAt
            +FireStatus status
            +String reporterId
            +createReport()
            +updateReport()
            +changeStatus()
        }
        class FireLocation {
            +Long id
            +Double latitude
            +Double longitude
            +String address
            +validateCoordinates()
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
    }

    namespace MS2_VolunteerIntervention {
        class Volunteer {
            +Long id
            +String firstName
            +String lastName
            +String email
            +String phone
            +VolunteerStatus status
            +updateAvailability()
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
            +addMember()
            +removeMember()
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
            +assignTeam()
            +changeStatus()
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
    }

    namespace MS3_ForestRisk {
        class Forest {
            +Long id
            +String name
            +String region
            +Double area
            +String forestType
            +addZone()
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
            +calculateScore()
        }
        class RiskLevel {
            <<enumeration>>
            LOW
            MEDIUM
            HIGH
            CRITICAL
        }
    }

    namespace MS5_Notification {
        class Notification {
            +String id
            +String eventId
            +String eventType
            +String title
            +String message
            +NotificationChannel channel
            +NotificationStatus status
            +LocalDateTime createdAt
            +markAsSent()
            +markAsFailed()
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
    }

    namespace Contrat_Evenements {
        class DomainEvent {
            +UUID eventId
            +String eventType
            +Integer eventVersion
            +Instant occurredAt
            +String producer
            +String correlationId
            +JsonNode payload
        }
        class EventConsumerRecord {
            +String eventId
            +Instant consumedAt
            +String consumer
            +String processingStatus
        }
    }

    %% Relations internes MS1
    FireReport "1" *-- "1" FireLocation : localisation
    FireReport "1" *-- "0..*" FireImage : pièces jointes
    FireReport "1" *-- "0..*" FireStatusHistory : historique
    FireReport --> FireStatus : statut

    %% Relations internes MS2
    Volunteer "*" -- "*" Skill : compétences
    Volunteer "1" -- "0..*" TeamMember : adhésions
    Team "1" -- "1..*" TeamMember : membres
    Team "1" -- "0..*" Intervention : interventions
    Volunteer --> VolunteerStatus
    Intervention --> InterventionStatus

    %% Relations internes MS3
    Forest "1" *-- "1..*" ForestZone : zones
    ForestZone "1" *-- "0..*" Vegetation : végétation
    ForestZone "1" *-- "0..*" EnvironmentalData : observations
    ForestZone "1" *-- "0..*" RiskAssessment : évaluations
    RiskAssessment --> RiskLevel : niveau

    %% Relations internes MS5
    Notification "1" *-- "1..*" NotificationRecipient : destinataires
    Notification "1" *-- "0..*" NotificationHistory : tentatives
    Notification --> NotificationChannel : canal
    Notification --> NotificationStatus : état

    %% Références logiques entre services (aucune relation JPA)
    Intervention ..> FireReport : fireReportId (OpenFeign)
    FireReport ..> ForestZone : consulte la zone (OpenFeign)

    %% Événements asynchrones (RabbitMQ)
    FireReport ..> DomainEvent : publie FIRE_REPORTED / FIRE_STATUS_CHANGED
    Intervention ..> DomainEvent : publie VOLUNTEER_ASSIGNED / INTERVENTION_COMPLETED
    RiskAssessment ..> DomainEvent : publie HIGH_RISK_DETECTED
    DomainEvent "1" ..> "0..*" Notification : eventId
    DomainEvent "1" --> "0..1" EventConsumerRecord : idempotence
```
