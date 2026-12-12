# Forest Fire Management & Volunteer Coordination
# Diagrammes de conception — Version 2.0

> **Version :** Architecture à 5 microservices (MS1, MS2, MS3, MS4, MS5-AI)  
> **Équipe :** 4 étudiants  
> **Statut :** Conception / préparation de Validation  
> **Format :** Mermaid — compatible avec GitHub, GitLab et VS Code (extension Mermaid)
> **Nouveautés v2 :** MS4 Equipment & Resource Management + MS5 migré vers Python/FastAPI avec pipeline IA

---

## 0. Répartition officielle

| ID | Microservice | Responsable | Stack | Base de données |
|---|---|---|---|---|
| MS1 | Fire Reporting & Monitoring | Étudiant 1 | Java / Spring Boot | H2 — `fire_db` |
| MS2 | Volunteer & Intervention Management | Étudiant 2 | Java / Spring Boot | H2 — `volunteer_db` |
| MS3 | Forest Management & Risk Assessment | Étudiant 3 | Java / Spring Boot | H2 — `forest_db` |
| MS4 | Equipment & Resource Management | Étudiant 4 | Java / Spring Boot | PostgreSQL — `equipment_db` |
| MS5 | AI-Powered Notification & Event Management | **Partagé — 4 étudiants** | **Python / FastAPI** | **MongoDB — `notification_db`** |

**Architecture polyglotte :** MS1–MS4 utilisent Java/Spring Boot. MS5 utilise intentionnellement Python/FastAPI pour démontrer l'interopérabilité technologique et exploiter l'écosystème Python pour l'IA/ML.

---

# 1. Architecture globale

```mermaid
flowchart TB
    ACTORS["Citoyens · Volontaires · Coordinateurs · Responsables forestiers · Logisticiens"]
    FE["Frontend Angular"]

    subgraph HOST["DOCKER HOST — Infrastructure commune"]
        direction TB

        KC["Keycloak<br/>Authentification · rôles · JWT"]
        GW["API Gateway<br/>Spring Cloud Gateway"]
        EUR["Eureka Server<br/>Service Discovery"]
        CFG["Config Server<br/>Configuration centralisée"]

        subgraph SERVICES["MICROSERVICES"]
            direction LR
            MS1["MS1<br/>Fire Reporting<br/>Java / Spring Boot<br/><b>Étudiant 1</b>"]
            MS2["MS2<br/>Volunteer &<br/>Intervention<br/>Java / Spring Boot<br/><b>Étudiant 2</b>"]
            MS3["MS3<br/>Forest & Risk<br/>Java / Spring Boot<br/><b>Étudiant 3</b>"]
            MS4["MS4<br/>Equipment &<br/>Resource<br/>Java / Spring Boot<br/><b>Étudiant 4</b>"]
            MS5["MS5<br/>AI Notification<br/>Python / FastAPI<br/><b>Partagé — équipe</b>"]
        end

        subgraph DATABASES["BASES DE DONNÉES — une base par microservice"]
            direction LR
            DB1[("DB1<br/>H2<br/>fire_db")]
            DB2[("DB2<br/>H2<br/>volunteer_db")]
            DB3[("DB3<br/>H2<br/>forest_db")]
            DB4[("DB4<br/>PostgreSQL<br/>equipment_db")]
            DB5[("DB5<br/>MongoDB<br/>notification_db")]
        end

        MQ[("RabbitMQ<br/>Message Broker")]
        EXT["Fournisseur externe<br/>Email / SMS"]

        subgraph AI_ENGINE["Pipeline IA (MS5)"]
            direction LR
            PRI["Priority Scorer<br/>scikit-learn"]
            NLP["Event Summarizer<br/>Transformers"]
            ANO["Anomaly Detector<br/>Isolation Forest"]
        end
    end

    ACTORS --> FE
    FE -->|"HTTP / REST"| GW
    KC -. "Authentification et rôles" .-> GW

    GW --> MS1
    GW --> MS2
    GW --> MS3
    GW --> MS4
    GW --> MS5

    EUR -. "Enregistrement / découverte" .-> MS1
    EUR -.-> MS2
    EUR -.-> MS3
    EUR -.-> MS4
    EUR -.-> MS5

    MS1 --> DB1
    MS2 --> DB2
    MS3 --> DB3
    MS4 --> DB4
    MS5 --> DB5

    MS1 <-->|"REST / OpenFeign"| MS3
    MS2 -->|"REST / OpenFeign : vérifier signalement"| MS1
    MS4 -->|"REST / OpenFeign : vérifier intervention"| MS2
    MS2 -->|"REST / OpenFeign : ressources dispo"| MS4

    MS1 -->|"Événements métier"| MQ
    MS2 -->|"Événements métier"| MQ
    MS3 -->|"Événements métier"| MQ
    MS4 -->|"Événements métier"| MQ
    MQ -->|"Consommation asynchrone"| MS5

    MS5 --> PRI
    MS5 --> NLP
    MS5 --> ANO
    MS5 -->|"Envoi"| EXT
```

### Lecture de l'architecture

1. Les utilisateurs accèdent à l'application Angular.
2. Le Frontend envoie les requêtes REST à l'API Gateway.
3. Keycloak centralise l'authentification et les rôles (JWT).
4. Eureka assure l'enregistrement et la découverte des microservices.
5. Chaque microservice possède et contrôle sa propre base de données.
6. OpenFeign/REST est utilisé pour les appels synchrones inter-services.
7. RabbitMQ transporte les événements métier vers MS5.
8. **MS5 applique un pipeline IA** (priorité, NLP, anomalie) avant d'envoyer les notifications.
9. L'architecture est **polyglotte** : Java/Spring Boot (MS1–MS4) + Python/FastAPI (MS5).

---

# 2. Étudiant 1 — MS1 : Fire Reporting & Monitoring

**Base :** H2 (`fire_db`) | **Package :** `com.project.fire`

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

## 2.2 Séquence — déclaration d'un incendie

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
    participant N as MS5 AI Notification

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
    N->>N: Pipeline IA : Priority → NLP → Anomaly
    N->>N: Envoyer notification
```

---

# 3. Étudiant 2 — MS2 : Volunteer & Intervention Management

**Base :** H2 (`volunteer_db`) | **Package :** `com.project.volunteer`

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

## 3.2 Séquence — affectation d'une équipe

```mermaid
sequenceDiagram
    autonumber
    actor Coordinator as Coordinateur
    participant FE as Angular
    participant GW as API Gateway
    participant V as MS2 Volunteer
    participant F as MS1 Fire Reporting
    participant E as MS4 Equipment
    participant DB as H2 volunteer_db
    participant MQ as RabbitMQ
    participant N as MS5 AI Notification

    Coordinator->>FE: Choisir le signalement et l'équipe
    FE->>GW: POST /api/interventions
    GW->>V: Transmettre la demande
    V->>F: Vérifier fireReportId (OpenFeign)
    F-->>V: Signalement trouvé
    V->>V: Vérifier disponibilité et règles d'équipe
    V->>DB: Enregistrer l'intervention / affectation
    DB-->>V: Enregistrement confirmé
    V->>MQ: Publier VOLUNTEER_ASSIGNED
    V-->>FE: 201 Created
    FE-->>Coordinator: Afficher l'affectation
    Coordinator->>FE: Affecter ressources matérielles
    FE->>GW: POST /api/resource-assignments
    GW->>E: Affecter véhicule et équipement
    E->>V: Vérifier intervention (OpenFeign)
    V-->>E: Intervention confirmée
    E->>E: Enregistrer l'affectation
    E->>MQ: Publier RESOURCE_ASSIGNED
    MQ-->>N: Livrer événements
    N->>N: Pipeline IA → Notifications
```

---

# 4. Étudiant 3 — MS3 : Forest Management & Risk Assessment

**Base :** H2 (`forest_db`) | **Package :** `com.project.forest`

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

## 4.2 Séquence — détection d'un risque élevé

```mermaid
sequenceDiagram
    autonumber
    actor Manager as Gestionnaire forestier
    participant FE as Angular
    participant GW as API Gateway
    participant R as MS3 Forest & Risk
    participant DB as H2 forest_db
    participant MQ as RabbitMQ
    participant N as MS5 AI Notification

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
        N->>N: Pipeline IA : Priority=CRITICAL, NLP summary, Anomaly check
        N->>N: Envoyer alerte urgente
    else Niveau LOW ou MEDIUM
        R->>R: Aucun événement d'alerte élevé
    end
    R-->>FE: 201 Created
    FE-->>Manager: Afficher l'évaluation
```

---

# 5. Étudiant 4 — MS4 : Equipment & Resource Management

**Base :** PostgreSQL (`equipment_db`) | **Package :** `com.project.equipment`

## 5.1 Diagramme de classes

```mermaid
classDiagram
    direction TB

    class Equipment {
        +Long id
        +String name
        +String type
        +String serialNumber
        +EquipmentStatus status
        +String location
        +LocalDate acquisitionDate
        +LocalDate lastMaintenanceDate
        +LocalDate nextMaintenanceDate
        +updateStatus()
        +isMaintenanceOverdue() boolean
    }

    class Vehicle {
        +Long id
        +String registrationNumber
        +String vehicleType
        +String model
        +Integer capacity
        +VehicleStatus status
        +Double mileage
        +String location
        +updateStatus()
    }

    class ResourceAssignment {
        +Long id
        +Long interventionId
        +Long equipmentId
        +Long vehicleId
        +AssignmentStatus status
        +LocalDateTime assignedAt
        +LocalDateTime returnedAt
        +String notes
        +assign()
        +markReturned()
    }

    class MaintenanceRecord {
        +Long id
        +Long equipmentId
        +Long vehicleId
        +String maintenanceType
        +String description
        +MaintenanceStatus status
        +LocalDateTime scheduledDate
        +LocalDateTime completedDate
        +Double cost
        +String performedBy
        +complete()
    }

    class EquipmentStatus {
        <<enumeration>>
        AVAILABLE
        IN_USE
        IN_MAINTENANCE
        OUT_OF_SERVICE
    }

    class VehicleStatus {
        <<enumeration>>
        AVAILABLE
        DEPLOYED
        IN_MAINTENANCE
        OUT_OF_SERVICE
    }

    class AssignmentStatus {
        <<enumeration>>
        ASSIGNED
        IN_TRANSIT
        ACTIVE
        RETURNED
        LOST
    }

    class MaintenanceStatus {
        <<enumeration>>
        SCHEDULED
        IN_PROGRESS
        COMPLETED
        CANCELLED
    }

    Equipment --> EquipmentStatus : statut
    Vehicle --> VehicleStatus : statut
    ResourceAssignment --> AssignmentStatus : statut
    MaintenanceRecord --> MaintenanceStatus : statut

    Equipment "1" -- "0..*" ResourceAssignment : affectations
    Vehicle "1" -- "0..*" ResourceAssignment : affectations
    Equipment "1" -- "0..*" MaintenanceRecord : historique maintenance
    Vehicle "1" -- "0..*" MaintenanceRecord : historique maintenance
```

## 5.2 Responsabilités de l'étudiant 4

- Concevoir le modèle des équipements, véhicules et affectations avec PostgreSQL.
- Gérer l'inventaire complet du parc matériel.
- Créer et suivre les affectations de ressources aux interventions.
- Vérifier auprès de MS2 qu'une intervention existe avant d'affecter une ressource.
- Enregistrer et planifier les opérations de maintenance.
- Publier `RESOURCE_ASSIGNED` après l'enregistrement réussi d'une affectation.
- Publier `MAINTENANCE_OVERDUE` lorsqu'un équipement dépasse sa date de maintenance.
- Développer les tests unitaires et documenter l'API de MS4.

## 5.3 Séquence — affectation d'un véhicule à une intervention

```mermaid
sequenceDiagram
    autonumber
    actor Coordinator as Coordinateur / Logisticien
    participant FE as Angular
    participant GW as API Gateway
    participant E as MS4 Equipment
    participant V as MS2 Volunteer
    participant DB as PostgreSQL equipment_db
    participant MQ as RabbitMQ
    participant N as MS5 AI Notification

    Coordinator->>FE: Sélectionner intervention et véhicule
    FE->>GW: POST /api/resource-assignments
    GW->>E: Transmettre la demande
    E->>V: Vérifier interventionId (OpenFeign)
    V-->>E: Intervention confirmée
    E->>E: Vérifier disponibilité du véhicule
    E->>DB: Enregistrer ResourceAssignment, MAJ statut véhicule
    DB-->>E: Enregistrement confirmé
    E->>MQ: Publier RESOURCE_ASSIGNED
    E-->>FE: 201 Created
    FE-->>Coordinator: Afficher l'affectation
    MQ-->>N: Livrer RESOURCE_ASSIGNED
    N->>N: Pipeline IA → Notification envoyée
```

## 5.4 Séquence — détection de maintenance en retard

```mermaid
sequenceDiagram
    autonumber
    participant SCH as Scheduled Job (MS4)
    participant DB as PostgreSQL equipment_db
    participant MQ as RabbitMQ
    participant N as MS5 AI Notification

    SCH->>DB: Requête : équipements avec nextMaintenanceDate < NOW
    DB-->>SCH: Liste des équipements en retard
    loop Pour chaque équipement en retard
        SCH->>SCH: Vérifier si alerte déjà envoyée
        SCH->>MQ: Publier MAINTENANCE_OVERDUE
    end
    MQ-->>N: Livrer MAINTENANCE_OVERDUE
    N->>N: Pipeline IA : Priority=HIGH, NLP summary
    N->>N: Envoyer alerte au responsable logistique
```

---

# 6. MS5 — AI-Powered Notification & Event Management (Python / FastAPI)

**Responsabilité :** les 4 étudiants contribuent à MS5.  
**Stack :** Python 3.11+ / FastAPI / MongoDB / scikit-learn + Transformers  
**Package :** `app/`

## 6.1 Diagramme de classes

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
        +NotificationPriority priority
        +String aiSummary
        +Boolean isAnomalous
        +List~String~ recipients
        +DateTime createdAt
        +DateTime sentAt
        +markAsSent()
        +markAsFailed()
    }

    class NotificationRecipient {
        +String id
        +String userId
        +String email
        +String phone
    }

    class DeliveryAttempt {
        +String id
        +String notificationId
        +NotificationChannel channel
        +String status
        +DateTime attemptedAt
        +String errorMessage
    }

    class ProcessedEvent {
        +String eventId
        +String eventType
        +DateTime processedAt
        +String processingStatus
    }

    class PriorityScorer {
        +model: RandomForest
        +score(eventType, payload) Priority
        -extractFeatures() List~float~
        -ruleBasedScore() Priority
        -mlScore() Priority
    }

    class EventSummarizer {
        +pipeline: HuggingFacePipeline
        +summarize(eventType, payload) String
        +summarizeWithAI(rawText) String
    }

    class AnomalyDetector {
        +model: IsolationForest
        +threshold: float
        +recordEvent(eventType, payload) void
        +isAnomalous(eventType, payload) boolean
        +getStats() dict
    }

    class NotificationChannel {
        <<enumeration>>
        EMAIL
        SMS
        PUSH
    }

    class NotificationStatus {
        <<enumeration>>
        PENDING
        SENT
        FAILED
    }

    class NotificationPriority {
        <<enumeration>>
        LOW
        MEDIUM
        HIGH
        CRITICAL
    }

    Notification "1" *-- "1..*" NotificationRecipient : destinataires
    Notification "1" *-- "0..*" DeliveryAttempt : tentatives
    Notification --> NotificationChannel : canal
    Notification --> NotificationStatus : état
    Notification --> NotificationPriority : priorité IA

    Notification ..> PriorityScorer : scored by
    Notification ..> EventSummarizer : summarized by
    Notification ..> AnomalyDetector : checked by
    ProcessedEvent ..> Notification : idempotency
```

## 6.2 Pipeline IA de traitement des événements

```mermaid
flowchart LR
    EVT["Événement RabbitMQ"]
    IDP["1. Idempotency<br/>Check eventId"]
    PRI["2. AI Priority<br/>Scoring<br/>(scikit-learn)"]
    NLP["3. NLP<br/>Summarization<br/>(Transformers)"]
    ANO["4. Anomaly<br/>Detection<br/>(Isolation Forest)"]
    CRE["5. Create<br/>Notification"]
    DIS["6. Dispatch<br/>Email / SMS"]
    TRK["7. Delivery<br/>Tracking"]

    EVT --> IDP
    IDP -->|"New event"| PRI
    IDP -->|"Duplicate"| SKIP["Skip (ACK)"]
    PRI --> NLP
    NLP --> ANO
    ANO --> CRE
    CRE --> DIS
    DIS --> TRK

    style PRI fill:#e8f5e9,stroke:#2e7d32
    style NLP fill:#e3f2fd,stroke:#1565c0
    style ANO fill:#fff3e0,stroke:#ef6c00
```

## 6.3 Événements consommés

| Événement | Producteur | Routing Key | Queue | Description |
|---|---|---|---|---|
| `FIRE_REPORTED` | MS1 | `fire.reported` | `notification.fire` | Nouveau signalement |
| `FIRE_STATUS_CHANGED` | MS1 | `fire.status.changed` | `notification.fire` | Changement de statut |
| `VOLUNTEER_ASSIGNED` | MS2 | `volunteer.assigned` | `notification.volunteer` | Affectation volontaire |
| `INTERVENTION_COMPLETED` | MS2 | `intervention.completed` | `notification.volunteer` | Clôture intervention |
| `HIGH_RISK_DETECTED` | MS3 | `risk.high` | `notification.risk` | Seuil de risque atteint |
| `RESOURCE_ASSIGNED` | MS4 | `resource.assigned` | `notification.equipment` | Ressource affectée |
| `MAINTENANCE_OVERDUE` | MS4 | `maintenance.overdue` | `notification.equipment` | Maintenance en retard |

## 6.4 Topologie RabbitMQ

```mermaid
flowchart LR
    subgraph PRODUCERS["Producteurs"]
        P1["MS1 Fire<br/>(Spring Boot)"]
        P2["MS2 Volunteer<br/>(Spring Boot)"]
        P3["MS3 Forest<br/>(Spring Boot)"]
        P4["MS4 Equipment<br/>(Spring Boot)"]
    end

    EX[("Topic Exchange<br/>forest.events")]

    subgraph QUEUES["Queues durables"]
        Q1[["notification.fire"]]
        Q2[["notification.volunteer"]]
        Q3[["notification.risk"]]
        Q4[["notification.equipment"]]
    end

    C["MS5 AI Consumer<br/>(Python / FastAPI)"]

    subgraph AI_PIPELINE["Pipeline IA"]
        AI1["Priority Scorer"]
        AI2["NLP Summarizer"]
        AI3["Anomaly Detector"]
    end

    DB[("MongoDB<br/>notification_db")]
    EMAIL["Email Provider"]
    SMS["SMS Provider"]
    DLX[("Dead Letter Exchange")]
    DLQ[["Dead Letter Queue"]]

    P1 --> EX
    P2 --> EX
    P3 --> EX
    P4 --> EX

    EX --> Q1
    EX --> Q2
    EX --> Q3
    EX --> Q4

    Q1 --> C
    Q2 --> C
    Q3 --> C
    Q4 --> C

    C --> AI1
    AI1 --> AI2
    AI2 --> AI3
    AI3 --> DB
    C --> EMAIL
    C -. "si configuré" .-> SMS
    C -. "échec après retries" .-> DLX
    DLX --> DLQ
```

## 6.5 Séquence — traitement IA d'une notification

```mermaid
sequenceDiagram
    autonumber
    participant P as Producteur MS1/MS2/MS3/MS4
    participant EX as RabbitMQ Exchange
    participant Q as Queue notification
    participant C as MS5 FastAPI Consumer
    participant AI as AI Pipeline (Python)
    participant DB as MongoDB notification_db
    participant Provider as Email / SMS Provider
    participant DLQ as Dead Letter Queue

    P->>EX: Publier événement métier
    EX->>Q: Router selon routing key
    Q->>C: Livrer message
    C->>DB: Vérifier si eventId déjà traité
    alt Événement déjà traité
        DB-->>C: Déjà traité
        C-->>Q: ACK (pas de doublon)
    else Nouvel événement
        C->>AI: 1. Priority Scoring (scikit-learn)
        AI-->>C: Priority: HIGH
        C->>AI: 2. NLP Summarization (Transformers)
        AI-->>C: "🔥 Nouveau signalement near (36.8, 10.2)"
        C->>AI: 3. Anomaly Detection (Isolation Forest)
        AI-->>C: isAnomalous: false
        C->>DB: Créer Notification enrichie par IA
        DB-->>C: Enregistrement confirmé
        C->>Provider: Envoyer Email / SMS
        alt Envoi réussi
            Provider-->>C: Confirmation
            C->>DB: Marquer SENT + DeliveryAttempt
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

# 7. Diagramme des communications inter-microservices

```mermaid
flowchart TB
    MS1["MS1 — Fire Reporting<br/>(Java / Spring Boot)"]
    MS2["MS2 — Volunteer & Intervention<br/>(Java / Spring Boot)"]
    MS3["MS3 — Forest & Risk<br/>(Java / Spring Boot)"]
    MS4["MS4 — Equipment & Resource<br/>(Java / Spring Boot)"]
    MQ[("RabbitMQ")]
    MS5["MS5 — AI Notification<br/>(Python / FastAPI)"]

    MS1 <-->|"Synchrone : REST / OpenFeign<br/>informations de zone"| MS3
    MS2 -->|"Synchrone : REST / OpenFeign<br/>vérification du signalement"| MS1
    MS4 -->|"Synchrone : REST / OpenFeign<br/>vérification intervention"| MS2
    MS2 -->|"Synchrone : REST / OpenFeign<br/>ressources disponibles"| MS4

    MS1 -->|"Asynchrone : FIRE_REPORTED<br/>FIRE_STATUS_CHANGED"| MQ
    MS2 -->|"Asynchrone : VOLUNTEER_ASSIGNED<br/>INTERVENTION_COMPLETED"| MQ
    MS3 -->|"Asynchrone : HIGH_RISK_DETECTED"| MQ
    MS4 -->|"Asynchrone : RESOURCE_ASSIGNED<br/>MAINTENANCE_OVERDUE"| MQ

    MQ -->|"Consommation asynchrone<br/>+ Pipeline IA"| MS5
```

| Interaction | Type | Raison |
|---|---|---|
| MS1 ↔ MS3 | Synchrone — OpenFeign | MS1 a besoin du contexte d'une zone forestière |
| MS2 → MS1 | Synchrone — OpenFeign | MS2 doit vérifier le signalement avant l'intervention |
| MS4 → MS2 | Synchrone — OpenFeign | MS4 doit vérifier l'intervention avant d'affecter une ressource |
| MS2 → MS4 | Synchrone — OpenFeign | MS2 consulte les ressources disponibles |
| MS1 → MS5 via RabbitMQ | Asynchrone + IA | Notification enrichie par le pipeline IA |
| MS2 → MS5 via RabbitMQ | Asynchrone + IA | Notification enrichie par le pipeline IA |
| MS3 → MS5 via RabbitMQ | Asynchrone + IA | Alerte de risque avec scoring de priorité |
| MS4 → MS5 via RabbitMQ | Asynchrone + IA | Alerte ressource / maintenance |

---

# 8. Séquence globale — signalement, coordination, ressources et notification IA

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
    participant E as MS4 Equipment
    participant MQ as RabbitMQ
    participant N as MS5 AI Notification

    Citizen->>FE: Déclarer un incendie
    FE->>GW: POST /api/fires
    GW->>F: Créer signalement
    F->>R: Vérifier / récupérer zone (OpenFeign)
    R-->>F: Informations de zone
    F->>F: Valider et persister le signalement
    F->>MQ: FIRE_REPORTED
    F-->>FE: 201 Created
    MQ-->>N: Livrer FIRE_REPORTED
    N->>N: Pipeline IA → Priority: HIGH, NLP summary, Anomaly check
    N->>N: Envoyer alerte au coordinateur

    Coordinator->>FE: Organiser une intervention
    FE->>GW: POST /api/interventions
    GW->>V: Créer intervention
    V->>F: Vérifier fireReportId (OpenFeign)
    F-->>V: Signalement existant
    V->>V: Vérifier disponibilités et constituer équipe
    V->>V: Persister intervention / affectation
    V->>MQ: VOLUNTEER_ASSIGNED
    V-->>FE: 201 Created

    Coordinator->>FE: Affecter véhicule & équipement
    FE->>GW: POST /api/resource-assignments
    GW->>E: Affecter ressources
    E->>V: Vérifier intervention (OpenFeign)
    V-->>E: Intervention confirmée
    E->>E: Enregistrer ResourceAssignment
    E->>MQ: RESOURCE_ASSIGNED
    E-->>FE: 201 Created

    MQ-->>N: Livrer VOLUNTEER_ASSIGNED + RESOURCE_ASSIGNED
    N->>N: Pipeline IA → Notifications intelligentes
    N->>N: Envoyer ordres de mission aux volontaires et logisticiens
```

---

# 9. Contrat commun des événements (enrichi MS4)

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
    class ResourceAssignedPayload {
        +Long assignmentId
        +Long interventionId
        +Long equipmentId
        +Long vehicleId
        +String resourceType
    }
    class MaintenanceOverduePayload {
        +Long equipmentId
        +Long vehicleId
        +String equipmentName
        +LocalDate nextMaintenanceDate
        +Integer daysOverdue
    }
    class ProcessedEvent {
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
    DomainEvent --> ResourceAssignedPayload : payload schema
    DomainEvent --> MaintenanceOverduePayload : payload schema
    DomainEvent "1" --> "0..1" ProcessedEvent : idempotency
```

---

# 10. Diagramme de classes global consolidé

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
    }

    namespace MS2_VolunteerIntervention {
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
    }

    namespace MS3_ForestRisk {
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
    }

    namespace MS4_EquipmentResource {
        class Equipment {
            +Long id
            +String name
            +String type
            +String serialNumber
            +EquipmentStatus status
            +LocalDate lastMaintenanceDate
            +LocalDate nextMaintenanceDate
        }
        class Vehicle {
            +Long id
            +String registrationNumber
            +String vehicleType
            +String model
            +Integer capacity
            +VehicleStatus status
        }
        class ResourceAssignment {
            +Long id
            +Long interventionId
            +Long equipmentId
            +Long vehicleId
            +AssignmentStatus status
            +LocalDateTime assignedAt
            +LocalDateTime returnedAt
        }
        class MaintenanceRecord {
            +Long id
            +Long equipmentId
            +Long vehicleId
            +String maintenanceType
            +MaintenanceStatus status
            +LocalDateTime completedDate
        }
        class EquipmentStatus {
            <<enumeration>>
            AVAILABLE
            IN_USE
            IN_MAINTENANCE
            OUT_OF_SERVICE
        }
        class VehicleStatus {
            <<enumeration>>
            AVAILABLE
            DEPLOYED
            IN_MAINTENANCE
            OUT_OF_SERVICE
        }
        class AssignmentStatus {
            <<enumeration>>
            ASSIGNED
            IN_TRANSIT
            ACTIVE
            RETURNED
            LOST
        }
        class MaintenanceStatus {
            <<enumeration>>
            SCHEDULED
            IN_PROGRESS
            COMPLETED
            CANCELLED
        }
    }

    namespace MS5_AINotification {
        class Notification {
            +String id
            +String eventId
            +String eventType
            +String title
            +String message
            +NotificationPriority priority
            +String aiSummary
            +Boolean isAnomalous
            +NotificationStatus status
        }
        class NotificationRecipient {
            +String id
            +String userId
            +String email
            +String phone
        }
        class DeliveryAttempt {
            +String id
            +String notificationId
            +String status
            +DateTime attemptedAt
            +String errorMessage
        }
        class NotificationPriority {
            <<enumeration>>
            LOW
            MEDIUM
            HIGH
            CRITICAL
        }
        class NotificationStatus {
            <<enumeration>>
            PENDING
            SENT
            FAILED
        }
    }

    namespace EventContract {
        class DomainEvent {
            +UUID eventId
            +String eventType
            +Integer eventVersion
            +Instant occurredAt
            +String producer
            +JsonNode payload
        }
        class ProcessedEvent {
            +String eventId
            +Instant consumedAt
            +String processingStatus
        }
    }

    %% MS1 internal relations
    FireReport "1" *-- "1" FireLocation
    FireReport "1" *-- "0..*" FireImage
    FireReport "1" *-- "0..*" FireStatusHistory
    FireReport --> FireStatus

    %% MS2 internal relations
    Volunteer "*" -- "*" Skill
    Volunteer "1" -- "0..*" TeamMember
    Team "1" -- "1..*" TeamMember
    Team "1" -- "0..*" Intervention
    Volunteer --> VolunteerStatus
    Intervention --> InterventionStatus

    %% MS3 internal relations
    Forest "1" *-- "1..*" ForestZone
    ForestZone "1" *-- "0..*" Vegetation
    ForestZone "1" *-- "0..*" EnvironmentalData
    ForestZone "1" *-- "0..*" RiskAssessment
    RiskAssessment --> RiskLevel

    %% MS4 internal relations
    Equipment --> EquipmentStatus
    Vehicle --> VehicleStatus
    ResourceAssignment --> AssignmentStatus
    MaintenanceRecord --> MaintenanceStatus
    Equipment "1" -- "0..*" ResourceAssignment
    Vehicle "1" -- "0..*" ResourceAssignment
    Equipment "1" -- "0..*" MaintenanceRecord
    Vehicle "1" -- "0..*" MaintenanceRecord

    %% MS5 internal relations
    Notification "1" *-- "1..*" NotificationRecipient
    Notification "1" *-- "0..*" DeliveryAttempt
    Notification --> NotificationPriority
    Notification --> NotificationStatus

    %% Cross-service references (no JPA)
    Intervention ..> FireReport : fireReportId (OpenFeign)
    FireReport ..> ForestZone : consulte zone (OpenFeign)
    ResourceAssignment ..> Intervention : interventionId (OpenFeign)

    %% Event publishing
    FireReport ..> DomainEvent : FIRE_REPORTED / FIRE_STATUS_CHANGED
    Intervention ..> DomainEvent : VOLUNTEER_ASSIGNED / INTERVENTION_COMPLETED
    RiskAssessment ..> DomainEvent : HIGH_RISK_DETECTED
    ResourceAssignment ..> DomainEvent : RESOURCE_ASSIGNED
    Equipment ..> DomainEvent : MAINTENANCE_OVERDUE
    DomainEvent "1" ..> "0..*" Notification : eventId → AI Pipeline
    DomainEvent "1" --> "0..1" ProcessedEvent : idempotency
```

---

# 11. Contrôles de cohérence avant validation

- [ ] MS1 est attribué à l'étudiant 1 (Java / Spring Boot / H2).
- [ ] MS2 est attribué à l'étudiant 2 (Java / Spring Boot / H2).
- [ ] MS3 est attribué à l'étudiant 3 (Java / Spring Boot / H2).
- [ ] MS4 est attribué à l'étudiant 4 (Java / Spring Boot / PostgreSQL).
- [ ] MS5 est explicitement une responsabilité partagée (Python / FastAPI / MongoDB).
- [ ] L'architecture est polyglotte : Java (MS1–MS4) + Python (MS5).
- [ ] Chaque microservice possède sa propre base de données.
- [ ] Aucun microservice ne lit directement la base d'un autre.
- [ ] Les appels synchrones et événements asynchrones sont distingués.
- [ ] MS4 communique avec MS2 via OpenFeign (vérification d'intervention).
- [ ] MS5 intègre un pipeline IA : Priority Scoring + NLP + Anomaly Detection.
- [ ] 7 types d'événements sont documentés (incluant MS4).
- [ ] Les diagrammes de classes MS4 sont présents et cohérents.
- [ ] Les seuils du calcul de risque (MS3) sont documentés et testables.
- [ ] Tous les diagrammes ont été relus et validés par l'équipe.
