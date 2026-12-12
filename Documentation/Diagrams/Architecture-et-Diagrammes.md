# Forest Fire Management System
# Diagrammes de conception — Version 1.0

> **Version :** Architecture à 5 microservices polyglotte  
> **Équipe :** 4 étudiants  
> **MS1 à MS4 (individuels) :** Java / Spring Boot / H2  
> **MS5 (groupe, IA) :** Python / FastAPI / MongoDB / scikit-learn

---

## 0. Répartition officielle

| ID | Microservice | Responsable | Stack | Base de données |
|---|---|---|---|---|
| MS1 | Fire Reporting & Monitoring | Maram (individuel) | Java / Spring Boot | H2 — `fire_db` |
| MS2 | Volunteer & Intervention Management | Louay (individuel) | Java / Spring Boot | H2 — `volunteer_db` |
| MS3 | Equipment & Resource Management | Bridgeth (individuel) | Java / Spring Boot | H2 — `equipment_db` |
| MS4 | Alert & Mission Dispatch | Soumaya (individuel) | Java / Spring Boot | H2 — `notification_db` |
| **MS5** | **AI Forest Management & Risk Assessment** | **Groupe — 4 étudiants** | **Python / FastAPI** | **MongoDB — `forest_db`** |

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
            MS1["MS1<br/>Fire Reporting<br/>Java / Spring Boot<br/><b>Maram</b>"]
            MS2["MS2<br/>Volunteer &<br/>Intervention<br/>Java / Spring Boot<br/><b>Louay</b>"]
            MS3["MS3<br/>Equipment & Resource<br/>Java / Spring Boot<br/><b>Bridgeth</b>"]
            MS4["MS4<br/>Alert & Mission<br/>Dispatch<br/>Java / Spring Boot<br/><b>Soumaya</b>"]
            MS5["MS5 🤖<br/>AI Forest & Risk<br/>Python / FastAPI<br/><b>Groupe</b>"]
        end

        subgraph DATABASES["BASES DE DONNÉES"]
            direction LR
            DB1[("DB1 · H2<br/>fire_db")]
            DB2[("DB2 · H2<br/>volunteer_db")]
            DB3[("DB3 · H2<br/>equipment_db")]
            DB4[("DB4 · H2<br/>notification_db")]
            DB5[("DB5 · MongoDB<br/>forest_db")]
        end

        subgraph AI_ENGINE["Pipeline IA (MS5 — Python)"]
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

    MS1 -->|"REST : contexte zone forestière"| MS5
    MS2 -->|"REST / OpenFeign : vérifier signalement"| MS1
    MS3 -->|"REST / OpenFeign : vérifier intervention"| MS2
    MS2 -->|"REST / OpenFeign : ressources disponibles"| MS3

    MS5 --> PRI
    MS5 --> FWI
    MS5 --> ANO

    MS1 -->|"Événements"| MQ
    MS2 -->|"Événements"| MQ
    MS3 -->|"Événements"| MQ
    MS5 -->|"Événements"| MQ
    MQ -->|"Consommation"| MS4

    MS4 -->|"Envoi"| EXT
```

---

# 2. MS1 — Fire Reporting & Monitoring *(Maram)*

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

---

# 3. MS2 — Volunteer & Intervention Management *(Louay)*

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

---

# 4. MS3 — Equipment & Resource Management *(Bridgeth)*

**Stack :** Java / Spring Boot / H2

## 4.1 Diagramme de classes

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

---

# 5. MS4 — Alert & Mission Dispatch *(Soumaya)*

**Stack :** Java / Spring Boot / H2

## 5.1 Diagramme de classes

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

## 5.2 Communication avec RabbitMQ

```mermaid
flowchart LR
    subgraph PRODUCERS["Producteurs d'événements"]
        P1["MS1 — Fire Reporting"]
        P2["MS2 — Volunteer & Intervention"]
        P3["MS3 — Equipment & Resource"]
        P5["MS5 — AI Forest (Python)"]
    end

    MQ[("RabbitMQ<br/>Message Broker")]
    C["MS4 — Alert & Mission Dispatch<br/>(Spring Boot)"]
    DB[("H2 notification_db")]
    EXT["Services externes<br/>Email / SMS"]

    P1 -->|"Événements métier"| MQ
    P2 -->|"Événements métier"| MQ
    P3 -->|"Événements métier"| MQ
    P5 -->|"Événements métier"| MQ
    MQ -->|"Consommation"| C
    C --> DB
    C --> EXT
```

La nature précise des événements, les exchanges, les routing keys et les queues seront définis lors de la phase d'implémentation.

# 6. MS5 — AI Forest Management & Risk Assessment *(Groupe)*

**Stack :** Python / FastAPI / MongoDB / scikit-learn

## 6.1 Diagramme de classes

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

## 6.2 Pipeline IA de MS5

```mermaid
flowchart LR
    ENV["Données<br/>environnementales"]
    VEG["Données<br/>végétation"]
    ML["1. ML Risk<br/>Prediction<br/>(scikit-learn)"]
    FWI["2. Fire Weather<br/>Index (FWI)"]
    ANO["3. Anomaly<br/>Detection<br/>(Isolation Forest)"]
    ASS["4. Persist<br/>RiskAssessment"]
    PUB["5. Publier<br/>événement de risque"]

    ENV --> ML
    VEG --> ML
    ENV --> FWI
    ENV --> ANO
    ML --> ASS
    FWI --> ASS
    ANO --> ASS
    ASS -->|"si le risque le justifie"| PUB

    style ML fill:#e8f5e9,stroke:#2e7d32
    style FWI fill:#e3f2fd,stroke:#1565c0
    style ANO fill:#fff3e0,stroke:#ef6c00
```

---

# 7. Communications inter-microservices

```mermaid
flowchart TB
    MS1["MS1 — Fire Reporting<br/>(Java / Spring Boot)"]
    MS2["MS2 — Volunteer & Intervention<br/>(Java / Spring Boot)"]
    MS3["MS3 — Equipment & Resource<br/>(Java / Spring Boot)"]
    MS4["MS4 — Alert & Mission Dispatch<br/>(Java / Spring Boot)"]
    MS5["MS5 — AI Forest & Risk<br/>(Python / FastAPI)"]
    MQ[("RabbitMQ")]

    MS1 -->|"REST : contexte de zone forestière"| MS5
    MS2 -->|"OpenFeign : vérifier signalement"| MS1
    MS3 -->|"OpenFeign : vérifier intervention"| MS2
    MS2 -->|"OpenFeign : ressources disponibles"| MS3

    MS1 -->|"Événements métier"| MQ
    MS2 -->|"Événements métier"| MQ
    MS3 -->|"Événements métier"| MQ
    MS5 -->|"Événements métier"| MQ
    MQ -->|"Consommation"| MS4
```

| Interaction | Type | Description |
|---|---|---|
| MS1 → MS5 | REST | MS1 consulte le contexte d'une zone forestière |
| MS2 → MS1 | OpenFeign | MS2 vérifie l'existence d'un signalement |
| MS3 → MS2 | OpenFeign | MS3 vérifie une intervention |
| MS2 → MS3 | OpenFeign | MS2 consulte les ressources disponibles |
| Microservices → MS4 | RabbitMQ | MS4 consomme les événements métier pour gérer les alertes et notifications |

Les événements et la topologie RabbitMQ seront précisés lors de l'implémentation.

---

# 8. Diagramme de classes global consolidé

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
    namespace MS5_AIForest {
        class Forest { +String id; +String name; +String region }
        class ForestZone { +String id; +String forestId; +String riskCategory }
        class Vegetation { +String zoneId; +String vegetationType; +Double density }
        class EnvironmentalData { +Double temperature; +Double humidity; +Double windSpeed }
        class RiskAssessment { +Double riskScore; +RiskLevel riskLevel; +Double fwiIndex; +Boolean isAnomalous }
        class RiskLevel { <<enum>> LOW; MEDIUM; HIGH; CRITICAL }
    }
    namespace MS3_Equipment {
        class Equipment { +Long id; +String name; +EquipmentStatus status }
        class Vehicle { +Long id; +String registrationNumber; +VehicleStatus status }
        class ResourceAssignment { +Long interventionId; +AssignmentStatus status }
        class MaintenanceRecord { +String maintenanceType; +MaintenanceStatus status }
        class EquipmentStatus { <<enum>> AVAILABLE; IN_USE; IN_MAINTENANCE; OUT_OF_SERVICE }
        class VehicleStatus { <<enum>> AVAILABLE; DEPLOYED; IN_MAINTENANCE; OUT_OF_SERVICE }
        class AssignmentStatus { <<enum>> ASSIGNED; ACTIVE; RETURNED; LOST }
        class MaintenanceStatus { <<enum>> SCHEDULED; IN_PROGRESS; COMPLETED; CANCELLED }
    }
    namespace MS4_Alert {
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
    FireReport ..> ForestZone : contexte zone (REST)
    ResourceAssignment ..> Intervention : interventionId (OpenFeign)
```
