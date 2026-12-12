# 🌲 Forest Fire Management System

**Forest Fire Management System** est une plateforme distribuée de gestion et de prévention des incendies de forêt. Son objectif est de permettre de signaler les incendies en temps réel, organiser les interventions des volontaires, gérer les équipements et véhicules, surveiller les zones forestières avec de l'intelligence artificielle, et envoyer des alertes et ordres de mission.

L'architecture s'articule autour de **4 microservices métier individuels** et d'un **microservice IA de groupe** utilisant une stack technologique différente (Python/FastAPI).

---

## 1. Les acteurs de l'application

* **👤 Citoyen / Reporter** : Signale un incendie, transmet sa localisation GPS, joint des photos et suit l'état de son signalement.
* **👨‍🚒 Volontaire** : Gère son profil, compétences, disponibilité et consulte ses ordres de mission.
* **👨‍💼 Coordinateur / Administrateur** : Supervise les signalements, gère les volontaires, constitue les équipes, pilote les interventions et les affectations de ressources.
* **🌲 Responsable forestier** : Gère le référentiel des forêts, découpe les zones, saisit les données environnementales et analyse les évaluations de risques IA.
* **🔧 Responsable logistique** : Gère l'inventaire des équipements et véhicules, planifie la maintenance et affecte les ressources matérielles.

---

## 2. Architecture des Microservices & Use Cases

### 🔥 MS1 — Fire Reporting & Monitoring *(Individuel — Étudiant 1)*
* **Stack :** Java / Spring Boot / H2

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC01** | Report Fire | Signaler un nouvel incendie |
| **UC02** | Add Fire Location | Ajouter les coordonnées GPS |
| **UC03** | Upload Fire Images | Joindre des preuves photographiques |
| **UC04** | View Fire Reports | Consulter la liste des signalements |
| **UC05** | View Fire Details | Voir les détails complets |
| **UC06** | Update Fire Status | Modifier le statut |
| **UC07** | Track Fire Status | Suivre l'évolution en temps réel |
| **UC08** | View Fire History | Consulter l'historique des changements |
| **UC09** | Filter Fire Reports | Filtrer par statut, date ou région |

---

### 🚒 MS2 — Volunteer & Intervention Management *(Individuel — Étudiant 2)*
* **Stack :** Java / Spring Boot / H2

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC10** | Register Volunteer | Inscrire un nouveau volontaire |
| **UC11** | Manage Volunteer Profile | Modifier ses informations |
| **UC12** | Manage Skills | Gérer ses compétences |
| **UC13** | Update Availability | Modifier sa disponibilité |
| **UC14** | View Volunteers | Consulter l'annuaire |
| **UC15** | Create Team | Créer une équipe d'intervention |
| **UC16** | Assign Team Members | Affecter des volontaires à une équipe |
| **UC17** | Create Intervention | Créer une fiche d'intervention |
| **UC18** | Assign Team to Fire | Affecter une équipe à un incendie |
| **UC19** | Track Intervention | Suivre l'avancement |
| **UC20** | Complete Intervention | Clôturer une intervention |

---

### 🌳🤖 MS3 — AI Forest Management & Risk Assessment *(Groupe — 4 étudiants)*
* **Stack :** Python 3.11+ / FastAPI / MongoDB / scikit-learn
* **Objectif :** Cartographier les zones forestières et prédire les risques d'incendie avec l'IA

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC21** | Add Forest | Enregistrer une nouvelle forêt |
| **UC22** | Update Forest | Modifier les informations d'une forêt |
| **UC23** | Manage Forest Zones | Découper et gérer les sous-zones |
| **UC24** | Manage Vegetation | Enregistrer les types de végétation |
| **UC25** | Record Environmental Data | Saisir les relevés météo **(+ analyse IA)** |
| **UC26** | View Environmental Data | Consulter l'historique + stats IA |
| **UC27** | AI Risk Prediction | **Prédire le risque d'incendie via ML** |
| **UC28** | Fire Weather Index | **Calculer l'indice FWI enrichi par ML** |
| **UC29** | Environmental Anomaly Detection | **Détecter les patterns environnementaux inhabituels** |
| **UC30** | View Risk Map | Visualiser les zones selon leur niveau de risque |
| **UC31** | View Risk History | Consulter l'historique des évaluations |

**Capacités IA de MS3 :**

| Module IA | Technologie | Description |
|---|---|---|
| Risk Predictor | scikit-learn (Random Forest) | Prédiction du score de risque à partir de facteurs environnementaux et de végétation |
| Environmental Analyzer | scikit-learn (Isolation Forest) | Détection d'anomalies : pics de température, sécheresse, clusters géographiques |
| Fire Weather Index (FWI) | Algorithme + ML | Calcul d'indice météo-feu inspiré du système canadien, calibré localement |

---

### 🔧 MS4 — Equipment & Resource Management *(Individuel — Étudiant 4)*
* **Stack :** Java / Spring Boot / PostgreSQL

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC40** | Register Equipment | Enregistrer un équipement |
| **UC41** | Update Equipment | Modifier un équipement |
| **UC42** | View Equipment List | Consulter l'inventaire |
| **UC43** | Update Equipment Status | Changer le statut |
| **UC44** | Register Vehicle | Enregistrer un véhicule |
| **UC45** | Update Vehicle | Modifier un véhicule |
| **UC46** | View Vehicle Fleet | Consulter la flotte |
| **UC47** | Update Vehicle Status | Changer le statut d'un véhicule |
| **UC48** | Assign Resource | Affecter un équipement/véhicule à une intervention |
| **UC49** | Track Assignment | Suivre les affectations |
| **UC50** | Return Resource | Marquer le retour |
| **UC51** | Create Maintenance Record | Enregistrer une maintenance |
| **UC52** | View Maintenance History | Consulter l'historique |
| **UC53** | Detect Overdue Maintenance | Identifier les maintenances en retard |

---

### 🔔 MS5 — Notification, Alert & Mission Dispatch *(Individuel — Étudiant 3)*
* **Stack :** Java / Spring Boot / H2
* **Objectif :** Gérer les alertes, envoyer les notifications et dispatcher les ordres de mission aux équipes

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC55** | Receive Events | Écouter les événements RabbitMQ |
| **UC56** | Create Alert | Créer une alerte à partir d'un événement |
| **UC57** | Acknowledge Alert | Acquitter une alerte traitée |
| **UC58** | Dispatch Mission | Communiquer un ordre de mission à une équipe |
| **UC59** | Send Email | Envoyer une notification par e-mail |
| **UC60** | Send SMS | Envoyer une alerte critique par SMS |
| **UC61** | Notify Fire Report | Alerter lors d'un nouveau signalement |
| **UC62** | Notify High Risk | Alerter pour un risque élevé/critique |
| **UC63** | Notify Volunteer Assignment | Informer un volontaire de son affectation |
| **UC64** | Notify Resource Assignment | Alerter lors de l'affectation d'une ressource |
| **UC65** | Track Notification Status | Suivre le statut d'envoi |
| **UC66** | View Notification History | Consulter le journal |

---

## 3. Diagramme global des Use Cases

```mermaid
flowchart LR
    Citoyen(["👤 Citoyen"])
    Volontaire(["👨‍🚒 Volontaire"])
    Admin(["👨‍💼 Coordinateur"])
    Forestier(["🌲 Resp. forestier"])
    Logisticien(["🔧 Resp. logistique"])

    subgraph FFMS ["Forest Fire Management System"]
        subgraph MS1 ["MS1 — Fire Reporting<br/>Java · Étudiant 1"]
            UC_Rep["Signaler un incendie"]
            UC_GPS["Ajouter GPS et photos"]
            UC_ViewF["Consulter les signalements"]
            UC_Stat["Modifier le statut"]
        end

        subgraph MS2 ["MS2 — Volunteer & Intervention<br/>Java · Étudiant 2"]
            UC_Prof["Gérer profil & disponibilités"]
            UC_Team["Créer des équipes"]
            UC_Assign["Affecter une équipe"]
            UC_Track["Suivre les interventions"]
        end

        subgraph MS3 ["MS3 — AI Forest & Risk<br/>Python/FastAPI · Groupe 🤖"]
            UC_For["Gérer forêts et zones"]
            UC_Env["Données environnementales + IA"]
            UC_Risk["Prédiction IA du risque"]
            UC_FWI["Calcul FWI"]
        end

        subgraph MS4 ["MS4 — Equipment & Resource<br/>Java · Étudiant 4"]
            UC_Equip["Gérer équipements & véhicules"]
            UC_ResAssign["Affecter ressources"]
            UC_Maint["Planifier la maintenance"]
        end

        subgraph MS5 ["MS5 — Alert & Mission Dispatch<br/>Java · Étudiant 3"]
            UC_Evt["Recevoir événements"]
            UC_Alert["Gérer les alertes"]
            UC_Mission["Dispatcher les missions"]
            UC_Send["Envoyer Email / SMS"]
        end
    end

    Citoyen --> UC_Rep
    Citoyen --> UC_GPS
    Citoyen --> UC_ViewF

    Volontaire --> UC_Prof
    Volontaire --> UC_Track

    Admin --> UC_ViewF
    Admin --> UC_Stat
    Admin --> UC_Team
    Admin --> UC_Assign
    Admin --> UC_Track
    Admin --> UC_ResAssign
    Admin --> UC_Alert

    Forestier --> UC_For
    Forestier --> UC_Env
    Forestier --> UC_Risk
    Forestier --> UC_FWI

    Logisticien --> UC_Equip
    Logisticien --> UC_ResAssign
    Logisticien --> UC_Maint

    MS1 -.->|Événements| UC_Evt
    MS2 -.->|Événements| UC_Evt
    MS3 -.->|Événements| UC_Evt
    MS4 -.->|Événements| UC_Evt
    UC_Evt --> UC_Alert
    UC_Alert --> UC_Mission
    UC_Mission --> UC_Send
```

---

## 4. Diversité technologique

| Service | Langage | Framework | Base de données | Responsable |
|---|---|---|---|---|
| MS1 | Java | Spring Boot | H2 | Étudiant 1 (individuel) |
| MS2 | Java | Spring Boot | H2 | Étudiant 2 (individuel) |
| **MS3** | **Python** | **FastAPI** | **MongoDB** | **Groupe (IA)** |
| MS4 | Java | Spring Boot | PostgreSQL | Étudiant 4 (individuel) |
| MS5 | Java | Spring Boot | H2 | Étudiant 3 (individuel) |

> L'architecture polyglotte démontre la capacité des microservices à intégrer des technologies hétérogènes (Java + Python) communicant via REST et RabbitMQ.

---

## 5. Scénario complet d'intégration

1. **Déclaration (MS1) :** Un citoyen signale un départ de feu avec photo et GPS.
2. **Alerte (MS5) :** MS1 publie `FIRE_REPORTED`. MS5 crée l'alerte et notifie le coordinateur.
3. **Évaluation IA (MS3) :** Le responsable forestier lance une évaluation. Le **pipeline IA** (ML Risk Prediction + FWI + Anomaly Detection) calcule le risque.
4. **Alerte critique (MS5) :** Si risque HIGH/CRITICAL, MS3 publie `HIGH_RISK_DETECTED`. MS5 crée une alerte urgente.
5. **Organisation (MS2) :** Le coordinateur constitue une équipe et l'affecte à l'intervention.
6. **Affectation matérielle (MS4) :** Le coordinateur affecte un véhicule et des équipements.
7. **Dispatch (MS5) :** MS2 émet `VOLUNTEER_ASSIGNED`, MS4 émet `RESOURCE_ASSIGNED`. MS5 dispatche les ordres de mission.
8. **Intervention (MS2 + MS1 + MS4) :** Les statuts évoluent.
9. **Clôture (MS5) :** `INTERVENTION_COMPLETED` déclenche les notifications finales et le retour des ressources.
