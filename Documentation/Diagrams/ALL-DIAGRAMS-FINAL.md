# Forest Fire Management System
# Diagrammes de conception — Version 3.0

> **Version :** Architecture à 5 microservices polyglotte  
> **Équipe :** 4 étudiants  
> **MS3 (groupe, IA) :** Python / FastAPI / MongoDB / scikit-learn  
> **MS5 (individuel) :** Java / Spring Boot / H2 — alertes et dispatch de missions  
> **Config Server :** retiré de l'architecture

---

## 0. Répartition officielle

| ID | Microservice | Responsable | Stack | Base de données |
|---|---|---|---|---|
| MS1 | Fire Reporting & Monitoring | Étudiant 1 (individuel) | Java / Spring Boot | H2 — `fire_db` |
| MS2 | Volunteer & Intervention Management | Étudiant 2 (individuel) | Java / Spring Boot | H2 — `volunteer_db` |
| **MS3** | **AI Forest Management & Risk Assessment** | **Groupe — 4 étudiants** | **Python / FastAPI** | **MongoDB — `forest_db`** |
| MS4 | Equipment & Resource Management | Étudiant 4 (individuel) | Java / Spring Boot | PostgreSQL — `equipment_db` |
| MS5 | Notification, Alert & Mission Dispatch | Étudiant 3 (individuel) | Java / Spring Boot | H2 — `notification_db` |

---

# 1. Architecture globale

```mermaid
flowchart TB
    ACTORS["Citoyens · Volontaires · Coordinateurs · Resp. forestiers · Logisticiens"]
    FE["Frontend Angular"]

    subgraph HOST["DOCKER HOST"]
        direction TB

        KC["Keycloak<br/>Authentification · rôles · JWT"]
        GW["API Gateway<br/>Spring Cloud Gateway"]
        EUR["Eureka Server<br/>Service Discovery"]

        subgraph SERVICES["MICROSERVICES"]
            direction LR
            MS1["MS1<br/>Fire Reporting<br/>Java / Spring Boot<br/><b>Étudiant 1</b>"]
            MS2["MS2<br/>Volunteer &<br/>Intervention<br/>Java / Spring Boot<br/><b>Étudiant 2</b>"]
            MS3["MS3 🤖<br/>AI Forest & Risk<br/>Python / FastAPI<br/><b>Groupe</b>"]
            MS4["MS4<br/>Equipment &<br/>Resource<br/>Java / Spring Boot<br/><b>Étudiant 4</b>"]
            MS5["MS5<br/>Alert & Mission<br/>Dispatch<br/>Java / Spring Boot<br/><b>Étudiant 3</b>"]
        end

        subgraph DATABASES["BASES DE DONNÉES"]
            direction LR
            DB1[("DB1 · H2<br/>fire_db")]
            DB2[("DB2 · H2<br/>volunteer_db")]
            DB3[("DB3 · MongoDB<br/>forest_db")]
            DB4[("DB4 · PostgreSQL<br/>equipment_db")]
            DB5[("DB5 · H2<br/>notification_db")]
        end

        subgraph AI_ENGINE["Pipeline IA (MS3 — Python)"]
            direction LR
            PRI["Risk Predictor<br/>scikit-learn"]
            FWI["Fire Weather<br/>Index"]
            ANO["Environmental<br/>Anomaly Detector"]
        end

        MQ[("RabbitMQ<br/>Message Broker")]
        EXT["Fournisseur externe<br/>Email / SMS"]
    end

    ACTORS --> FE
    FE -->|"HTTP / REST"| GW
    KC -. "Auth JWT" .-> GW

    GW --> MS1
    GW --> MS2
    GW --> MS3
    GW --> MS4
    GW --> MS5

    EUR -.-> MS1
    EUR -.-> MS2
    EUR -.-> MS3
    EUR -.-> MS4
    EUR -.-> MS5

    MS1 --> DB1
    MS2 --> DB2
    MS3 --> DB3
    MS4 --> DB4
    MS5 --> DB5

    MS1 -->|"REST : zone info"| MS3
    MS2 -->|"REST / OpenFeign : vérifier signalement"| MS1
    MS4 -->|"REST / OpenFeign : vérifier intervention"| MS2
    MS2 -->|"REST / OpenFeign : ressources dispo"| MS4

    MS3 --> PRI
    MS3 --> FWI
    MS3 --> ANO

    MS1 -->|"Événements"| MQ
    MS2 -->|"Événements"| MQ
    MS3 -->|"Événements"| MQ
    MS4 -->|"Événements"| MQ
    MQ -->|"Consommation"| MS5

    MS5 -->|"Envoi"| EXT
```

---

# 2. MS1 — Fire Reporting & Monitoring *(Étudiant 1)*

**Stack :** Java / Spring Boot / H2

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

## 2.2 Séquence — signalement d'un incendie

```mermaid
sequenceDiagram
    autonumber
    actor Citizen as Citoyen
    participant FE as Angular
    participant GW as API Gateway
    participant F as MS1 Fire
    participant R as MS3 AI Forest
    participant DB as H2 fire_db
    participant MQ as RabbitMQ
    participant N as MS5 Alert

    Citizen->>FE: Formulaire de signalement
    FE->>GW: POST /api/fires
    GW->>F: Transmettre requête
    F->>R: Consulter zone (REST)
    R-->>F: Info zone + risque actuel
    F->>DB: Enregistrer FireReport
    F->>MQ: Publier FIRE_REPORTED
    F-->>FE: 201 Created
    MQ-->>N: Livrer FIRE_REPORTED
    N->>N: Créer alerte + notifier coordinateur
```

---

# 3. MS2 — Volunteer & Intervention Management *(Étudiant 2)*

**Stack :** Java / Spring Boot / H2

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

## 3.2 Séquence — affectation complète

```mermaid
sequenceDiagram
    autonumber
    actor Coord as Coordinateur
    participant FE as Angular
    participant GW as API Gateway
    participant V as MS2 Volunteer
    participant F as MS1 Fire
    participant E as MS4 Equipment
    participant MQ as RabbitMQ
    participant N as MS5 Alert

    Coord->>FE: Créer intervention + affecter équipe
    FE->>GW: POST /api/interventions
    GW->>V: Transmettre
    V->>F: Vérifier fireReportId (OpenFeign)
    F-->>V: Signalement confirmé
    V->>V: Vérifier disponibilité
    V->>V: Persister intervention
    V->>MQ: Publier VOLUNTEER_ASSIGNED
    V-->>FE: 201 Created

    Coord->>FE: Affecter véhicule & équipement
    FE->>GW: POST /api/resource-assignments
    GW->>E: Transmettre
    E->>V: Vérifier intervention (OpenFeign)
    V-->>E: OK
    E->>E: Enregistrer ResourceAssignment
    E->>MQ: Publier RESOURCE_ASSIGNED
    E-->>FE: 201 Created

    MQ-->>N: Livrer événements
    N->>N: Créer alertes + dispatcher missions aux volontaires
```

---

# 4. MS3 — AI Forest Management & Risk Assessment *(Groupe)*

**Stack :** Python / FastAPI / MongoDB / scikit-learn

## 4.1 Diagramme de classes

```mermaid
classDiagram
    direction TB
    class Forest {
        +String id
        +String name
        +String region
        +Double area
        +String forestType
    }
    class ForestZone {
        +String id
        +String forestId
        +String name
        +Double latitude
        +Double longitude
        +Double area
        +String riskCategory
    }
    class Vegetation {
        +String id
        +String zoneId
        +String vegetationType
        +Double density
        +String flammability
    }
    class EnvironmentalData {
        +String id
        +String zoneId
        +Double temperature
        +Double humidity
        +Double windSpeed
        +Double precipitation
        +String source
        +DateTime recordedAt
    }
    class RiskAssessment {
        +String id
        +String zoneId
        +Double riskScore
        +RiskLevel riskLevel
        +String formulaVersion
        +Double fwiIndex
        +String fwiDangerClass
        +List~String~ environmentalAlerts
        +Boolean isAnomalous
        +Double droughtIndex
        +DateTime assessedAt
    }
    class RiskPredictor {
        +model: RandomForest
        +predict(temp, hum, wind, veg) tuple
        -algorithmicPredict() tuple
        -mlPredict() tuple
    }
    class EnvironmentalAnalyzer {
        +model: IsolationForest
        +analyze(zoneId, temp, hum, wind) dict
        +getZoneStats(zoneId) dict
    }
    class FireWeatherIndex {
        +calculate(temp, hum, wind, rain) dict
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
    RiskAssessment ..> RiskPredictor : predicted by
    RiskAssessment ..> EnvironmentalAnalyzer : analyzed by
    RiskAssessment ..> FireWeatherIndex : FWI calculated by
```

## 4.2 Pipeline IA de MS3

```mermaid
flowchart LR
    ENV["Données<br/>environnementales"]
    VEG["Données<br/>végétation"]
    ML["1. ML Risk<br/>Prediction<br/>(scikit-learn)"]
    FWI["2. Fire Weather<br/>Index (FWI)"]
    ANO["3. Anomaly<br/>Detection<br/>(Isolation Forest)"]
    ASS["4. Persist<br/>RiskAssessment"]
    PUB["5. Publish<br/>HIGH_RISK_DETECTED"]

    ENV --> ML
    VEG --> ML
    ENV --> FWI
    ENV --> ANO
    ML --> ASS
    FWI --> ASS
    ANO --> ASS
    ASS -->|"score ≥ seuil"| PUB

    style ML fill:#e8f5e9,stroke:#2e7d32
    style FWI fill:#e3f2fd,stroke:#1565c0
    style ANO fill:#fff3e0,stroke:#ef6c00
```

## 4.3 Séquence — évaluation IA du risque

```mermaid
sequenceDiagram
    autonumber
    actor Manager as Resp. forestier
    participant FE as Angular
    participant GW as API Gateway
    participant R as MS3 AI Forest (Python)
    participant DB as MongoDB forest_db
    participant MQ as RabbitMQ
    participant N as MS5 Alert

    Manager->>FE: Saisir données environnementales
    FE->>GW: POST /api/environmental-data
    GW->>R: Transmettre
    R->>R: Valider les données
    R->>DB: Enregistrer EnvironmentalData
    R-->>FE: 201 Created (+ analyse IA)

    Manager->>FE: Lancer évaluation du risque
    FE->>GW: POST /api/risk-assessments/zones/{id}
    GW->>R: Transmettre
    R->>DB: Récupérer données env + végétation
    R->>R: 1. ML Risk Prediction (scikit-learn)
    R->>R: 2. Fire Weather Index (FWI)
    R->>R: 3. Environmental Anomaly Detection
    R->>DB: Enregistrer RiskAssessment
    alt Score ≥ seuil HIGH ou CRITICAL
        R->>MQ: Publier HIGH_RISK_DETECTED
        MQ-->>N: Livrer l'événement
        N->>N: Créer alerte urgente + notifier
    end
    R-->>FE: 201 Created (évaluation IA complète)
```

---

# 5. MS4 — Equipment & Resource Management *(Étudiant 4)*

**Stack :** Java / Spring Boot / PostgreSQL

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
        +Double mileage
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
        +LocalDateTime scheduledDate
        +LocalDateTime completedDate
        +Double cost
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
    Equipment --> EquipmentStatus
    Vehicle --> VehicleStatus
    ResourceAssignment --> AssignmentStatus
    MaintenanceRecord --> MaintenanceStatus
    Equipment "1" -- "0..*" ResourceAssignment
    Vehicle "1" -- "0..*" ResourceAssignment
    Equipment "1" -- "0..*" MaintenanceRecord
    Vehicle "1" -- "0..*" MaintenanceRecord
```

## 5.2 Séquence — affectation de ressources

```mermaid
sequenceDiagram
    autonumber
    actor Coord as Coordinateur
    participant FE as Angular
    participant GW as API Gateway
    participant E as MS4 Equipment
    participant V as MS2 Volunteer
    participant DB as PostgreSQL equipment_db
    participant MQ as RabbitMQ
    participant N as MS5 Alert

    Coord->>FE: Sélectionner intervention et véhicule
    FE->>GW: POST /api/resource-assignments
    GW->>E: Transmettre
    E->>V: Vérifier interventionId (OpenFeign)
    V-->>E: Intervention confirmée
    E->>E: Vérifier disponibilité
    E->>DB: Enregistrer ResourceAssignment
    E->>MQ: Publier RESOURCE_ASSIGNED
    E-->>FE: 201 Created
    MQ-->>N: Livrer RESOURCE_ASSIGNED
    N->>N: Créer alerte + notifier logisticien
```

---

# 6. MS5 — Notification, Alert & Mission Dispatch *(Étudiant 3)*

**Stack :** Java / Spring Boot / H2

## 6.1 Diagramme de classes

```mermaid
classDiagram
    direction TB
    class Alert {
        +Long id
        +String eventId
        +String eventType
        +String title
        +String description
        +AlertStatus status
        +AlertPriority priority
        +LocalDateTime createdAt
        +LocalDateTime acknowledgedAt
        +String acknowledgedBy
    }
    class Notification {
        +Long id
        +Long alertId
        +String title
        +String message
        +NotificationChannel channel
        +NotificationStatus status
        +LocalDateTime createdAt
        +LocalDateTime sentAt
    }
    class NotificationRecipient {
        +Long id
        +Long notificationId
        +String userId
        +String email
        +String phone
    }
    class NotificationHistory {
        +Long id
        +Long notificationId
        +String deliveryStatus
        +Integer attemptNumber
        +LocalDateTime attemptedAt
        +String errorMessage
    }
    class AlertStatus {
        <<enumeration>>
        NEW
        ACKNOWLEDGED
        RESOLVED
        EXPIRED
    }
    class AlertPriority {
        <<enumeration>>
        LOW
        MEDIUM
        HIGH
        CRITICAL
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
    Alert --> AlertStatus
    Alert --> AlertPriority
    Alert "1" -- "0..*" Notification : déclenche
    Notification "1" *-- "1..*" NotificationRecipient
    Notification "1" *-- "0..*" NotificationHistory
    Notification --> NotificationChannel
    Notification --> NotificationStatus
```

## 6.2 Topologie RabbitMQ

```mermaid
flowchart LR
    subgraph PRODUCERS["Producteurs (Java + Python)"]
        P1["MS1 Fire<br/>(Spring Boot)"]
        P2["MS2 Volunteer<br/>(Spring Boot)"]
        P3["MS3 Forest<br/>(FastAPI / Python)"]
        P4["MS4 Equipment<br/>(Spring Boot)"]
    end

    EX[("Topic Exchange<br/>forest.events")]

    subgraph QUEUES["Queues durables"]
        Q1[["notification.fire"]]
        Q2[["notification.volunteer"]]
        Q3[["notification.risk"]]
        Q4[["notification.equipment"]]
    end

    C["MS5 Consumer<br/>(Spring Boot)"]
    DB[("H2 notification_db")]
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

    C --> DB
    C --> EMAIL
    C -. "si configuré" .-> SMS
    C -. "échec" .-> DLX
    DLX --> DLQ
```

## 6.3 Séquence — traitement d'un événement

```mermaid
sequenceDiagram
    autonumber
    participant P as Producteur MS1/MS2/MS3/MS4
    participant EX as RabbitMQ Exchange
    participant Q as Queue
    participant C as MS5 Consumer (Spring Boot)
    participant DB as H2 notification_db
    participant Prov as Email / SMS Provider

    P->>EX: Publier événement métier
    EX->>Q: Router via routing key
    Q->>C: Livrer message
    C->>DB: Vérifier eventId (idempotence)
    alt Déjà traité
        C-->>Q: ACK
    else Nouvel événement
        C->>DB: Créer Alert
        C->>C: Déterminer destinataires et priorité
        C->>DB: Créer Notification(s)
        C->>Prov: Envoyer Email/SMS
        alt Envoi réussi
            Prov-->>C: OK
            C->>DB: Marquer SENT + NotificationHistory
            C-->>Q: ACK
        else Échec
            Prov-->>C: Erreur
            C->>DB: Marquer FAILED + NotificationHistory
            C->>C: Retry ou DLQ
        end
    end
```

---

# 7. Communications inter-microservices

```mermaid
flowchart TB
    MS1["MS1 — Fire Reporting<br/>(Java / Spring Boot)"]
    MS2["MS2 — Volunteer & Intervention<br/>(Java / Spring Boot)"]
    MS3["MS3 — AI Forest & Risk<br/>(Python / FastAPI) 🤖"]
    MS4["MS4 — Equipment & Resource<br/>(Java / Spring Boot)"]
    MQ[("RabbitMQ")]
    MS5["MS5 — Alert & Mission Dispatch<br/>(Java / Spring Boot)"]

    MS1 -->|"REST : zone info"| MS3
    MS2 -->|"OpenFeign : vérifier signalement"| MS1
    MS4 -->|"OpenFeign : vérifier intervention"| MS2
    MS2 -->|"OpenFeign : ressources dispo"| MS4

    MS1 -->|"FIRE_REPORTED<br/>FIRE_STATUS_CHANGED"| MQ
    MS2 -->|"VOLUNTEER_ASSIGNED<br/>INTERVENTION_COMPLETED"| MQ
    MS3 -->|"HIGH_RISK_DETECTED"| MQ
    MS4 -->|"RESOURCE_ASSIGNED<br/>MAINTENANCE_OVERDUE"| MQ

    MQ -->|"Consommation"| MS5
```

| Interaction | Type | Description |
|---|---|---|
| MS1 → MS3 | REST | MS1 consulte le contexte de zone forestière |
| MS2 → MS1 | OpenFeign | MS2 vérifie le signalement |
| MS4 → MS2 | OpenFeign | MS4 vérifie l'intervention |
| MS2 → MS4 | OpenFeign | MS2 consulte les ressources disponibles |
| MS1/MS2/MS3/MS4 → MS5 | RabbitMQ | Événements asynchrones vers alertes/notifications |

---

# 8. Séquence globale end-to-end

```mermaid
sequenceDiagram
    autonumber
    actor Citizen as Citoyen
    actor Coord as Coordinateur
    participant FE as Angular
    participant GW as API Gateway
    participant F as MS1 Fire
    participant R as MS3 AI Forest (Python)
    participant V as MS2 Volunteer
    participant E as MS4 Equipment
    participant MQ as RabbitMQ
    participant N as MS5 Alert & Dispatch

    Citizen->>FE: Déclarer un incendie
    FE->>GW: POST /api/fires
    GW->>F: Créer signalement
    F->>R: Consulter zone (REST)
    R-->>F: Zone info + risque actuel
    F->>F: Persister signalement
    F->>MQ: FIRE_REPORTED
    F-->>FE: 201 Created
    MQ-->>N: Livrer FIRE_REPORTED
    N->>N: Créer alerte + notifier coordinateur

    Note over R: Évaluation IA du risque
    R->>R: ML Risk Prediction + FWI + Anomaly
    R->>MQ: HIGH_RISK_DETECTED
    MQ-->>N: Livrer HIGH_RISK_DETECTED
    N->>N: Créer alerte CRITICAL + notification urgente

    Coord->>FE: Créer intervention
    FE->>GW: POST /api/interventions
    GW->>V: Créer intervention
    V->>F: Vérifier signalement (OpenFeign)
    F-->>V: OK
    V->>V: Persister
    V->>MQ: VOLUNTEER_ASSIGNED
    V-->>FE: 201 Created

    Coord->>FE: Affecter ressources
    FE->>GW: POST /api/resource-assignments
    GW->>E: Affecter
    E->>V: Vérifier intervention (OpenFeign)
    V-->>E: OK
    E->>E: Enregistrer
    E->>MQ: RESOURCE_ASSIGNED
    E-->>FE: 201 Created

    MQ-->>N: Livrer VOLUNTEER_ASSIGNED + RESOURCE_ASSIGNED
    N->>N: Dispatcher ordres de mission aux volontaires
```

---

# 9. Contrat commun des événements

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
        +Object payload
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
        +String forestZoneId
        +Double riskScore
        +String riskLevel
    }
    class ResourceAssignedPayload {
        +Long assignmentId
        +Long interventionId
        +Long equipmentId
        +Long vehicleId
    }
    class MaintenanceOverduePayload {
        +Long equipmentId
        +String equipmentName
        +LocalDate nextMaintenanceDate
        +Integer daysOverdue
    }
    DomainEvent --> FireReportedPayload
    DomainEvent --> FireStatusChangedPayload
    DomainEvent --> VolunteerAssignedPayload
    DomainEvent --> InterventionCompletedPayload
    DomainEvent --> HighRiskDetectedPayload
    DomainEvent --> ResourceAssignedPayload
    DomainEvent --> MaintenanceOverduePayload
```

---

# 10. Diagramme de classes global consolidé

```mermaid
classDiagram
    direction TB

    namespace MS1_Fire {
        class FireReport { +Long id; +String title; +FireStatus status }
        class FireLocation { +Double latitude; +Double longitude }
        class FireImage { +String imageUrl }
        class FireStatusHistory { +FireStatus oldStatus; +FireStatus newStatus }
        class FireStatus { <<enum>> REPORTED; VERIFIED; IN_PROGRESS; CONTROLLED; CLOSED }
    }
    namespace MS2_Volunteer {
        class Volunteer { +Long id; +String firstName; +VolunteerStatus status }
        class Skill { +Long id; +String name }
        class Team { +Long id; +String name }
        class TeamMember { +Long volunteerId; +String role }
        class Intervention { +Long id; +Long fireReportId; +InterventionStatus status }
        class VolunteerStatus { <<enum>> AVAILABLE; UNAVAILABLE; ON_MISSION }
        class InterventionStatus { <<enum>> PLANNED; ASSIGNED; IN_PROGRESS; COMPLETED; CANCELLED }
    }
    namespace MS3_AIForest {
        class Forest { +String id; +String name; +String region }
        class ForestZone { +String id; +String forestId; +String riskCategory }
        class Vegetation { +String zoneId; +String vegetationType; +Double density }
        class EnvironmentalData { +Double temperature; +Double humidity; +Double windSpeed }
        class RiskAssessment { +Double riskScore; +RiskLevel riskLevel; +Double fwiIndex; +Boolean isAnomalous }
        class RiskLevel { <<enum>> LOW; MEDIUM; HIGH; CRITICAL }
    }
    namespace MS4_Equipment {
        class Equipment { +Long id; +String name; +EquipmentStatus status }
        class Vehicle { +Long id; +String registrationNumber; +VehicleStatus status }
        class ResourceAssignment { +Long interventionId; +AssignmentStatus status }
        class MaintenanceRecord { +String maintenanceType; +MaintenanceStatus status }
        class EquipmentStatus { <<enum>> AVAILABLE; IN_USE; IN_MAINTENANCE; OUT_OF_SERVICE }
        class VehicleStatus { <<enum>> AVAILABLE; DEPLOYED; IN_MAINTENANCE; OUT_OF_SERVICE }
        class AssignmentStatus { <<enum>> ASSIGNED; ACTIVE; RETURNED; LOST }
        class MaintenanceStatus { <<enum>> SCHEDULED; IN_PROGRESS; COMPLETED; CANCELLED }
    }
    namespace MS5_Alert {
        class Alert { +Long id; +String eventId; +AlertStatus status; +AlertPriority priority }
        class Notification { +Long alertId; +NotificationChannel channel; +NotificationStatus status }
        class NotificationRecipient { +String userId; +String email }
        class NotificationHistory { +String deliveryStatus; +String errorMessage }
        class AlertStatus { <<enum>> NEW; ACKNOWLEDGED; RESOLVED; EXPIRED }
        class AlertPriority { <<enum>> LOW; MEDIUM; HIGH; CRITICAL }
        class NotificationChannel { <<enum>> EMAIL; SMS }
        class NotificationStatus { <<enum>> PENDING; SENT; FAILED }
    }

    %% MS1
    FireReport "1" *-- "1" FireLocation
    FireReport "1" *-- "0..*" FireImage
    FireReport "1" *-- "0..*" FireStatusHistory
    %% MS2
    Volunteer "*" -- "*" Skill
    Team "1" -- "1..*" TeamMember
    Team "1" -- "0..*" Intervention
    %% MS3
    Forest "1" *-- "1..*" ForestZone
    ForestZone "1" *-- "0..*" Vegetation
    ForestZone "1" *-- "0..*" EnvironmentalData
    ForestZone "1" *-- "0..*" RiskAssessment
    %% MS4
    Equipment "1" -- "0..*" ResourceAssignment
    Vehicle "1" -- "0..*" ResourceAssignment
    Equipment "1" -- "0..*" MaintenanceRecord
    Vehicle "1" -- "0..*" MaintenanceRecord
    %% MS5
    Alert "1" -- "0..*" Notification
    Notification "1" *-- "1..*" NotificationRecipient
    Notification "1" *-- "0..*" NotificationHistory

    %% Cross-service (no JPA)
    Intervention ..> FireReport : fireReportId (OpenFeign)
    FireReport ..> ForestZone : zone info (REST)
    ResourceAssignment ..> Intervention : interventionId (OpenFeign)
```

---

# 11. Contrôles de cohérence

- [ ] MS1, MS2, MS4 et MS5 sont individuels (Java / Spring Boot).
- [ ] **MS3 est le microservice IA de groupe (Python / FastAPI / MongoDB).**
- [ ] **MS5 est un service simple (alertes + missions + notifications).**
- [ ] **Config Server est absent de l'architecture.**
- [ ] Chaque microservice possède sa propre base de données.
- [ ] Le pipeline IA (Risk Predictor + FWI + Anomaly Detector) est dans MS3.
- [ ] MS5 consomme les 7 types d'événements via RabbitMQ/Spring AMQP.
- [ ] Les diagrammes de classes MS3 incluent les modules IA.
- [ ] MS3 publie depuis Python via aio-pika, MS5 consomme en Java.
