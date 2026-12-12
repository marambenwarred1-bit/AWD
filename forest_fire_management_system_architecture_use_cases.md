# 🌲 Forest Fire Management System

**Forest Fire Management System** est une plateforme distribuée de gestion et de prévention des incendies de forêt. Son objectif est de permettre de signaler les incendies en temps réel, organiser les interventions des volontaires, gérer les équipements et véhicules, surveiller les zones forestières, évaluer les risques d'incendie et envoyer des notifications intelligentes alimentées par l'IA.

Fonctionnellement, l'architecture s'articule autour de **4 microservices métier principaux** et d'un **système IA de notifications** utilisant une stack technologique différente (Python/FastAPI).

---

## 1. Les acteurs de l'application

Voici les cinq acteurs principaux qui interagissent avec la plateforme :

* **👤 Citoyen / Reporter** : Peut signaler un incendie, transmettre sa localisation GPS, joindre des photos et suivre l'état de son signalement.
* **👨‍🚒 Volontaire** : Peut gérer son profil, renseigner ses compétences, mettre à jour sa disponibilité et consulter ses ordres de mission / affectations.
* **👨‍💼 Coordinateur / Administrateur** : Supervise les signalements, gère les volontaires, constitue les équipes, pilote les interventions et gère les affectations de ressources.
* **🌲 Responsable forestier** : Gère le référentiel des forêts, découpe les zones forestières, saisit les données environnementales et analyse les évaluations de risques.
* **🔧 Responsable logistique** : Gère l'inventaire des équipements et véhicules, planifie la maintenance et affecte les ressources matérielles aux interventions.

---

## 2. Architecture des Microservices & Use Cases

### 🔥 MS1 — Fire Reporting & Monitoring
* **Responsable :** Étudiant 1
* **Stack :** Java / Spring Boot / H2
* **Objectif :** Permettre aux citoyens de signaler les incendies et aux administrateurs de suivre leur évolution.

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC01** | Report Fire | Signaler un nouvel incendie. |
| **UC02** | Add Fire Location | Ajouter les coordonnées GPS précises. |
| **UC03** | Upload Fire Images | Joindre des preuves photographiques. |
| **UC04** | View Fire Reports | Consulter la liste des signalements. |
| **UC05** | View Fire Details | Voir les détails complets d'un incendie. |
| **UC06** | Update Fire Status | Modifier le statut d'un incendie (ex: *En cours, Maîtrisé, Éteint*). |
| **UC07** | Track Fire Status | Suivre l'évolution du signalement en temps réel. |
| **UC08** | View Fire History | Consulter l'historique des changements d'état. |
| **UC09** | Filter Fire Reports | Filtrer les signalements par statut, date ou région. |

**Workflow type (MS1) :**
1. Un citoyen découvre un départ de feu et ouvre l'application.
2. Il saisit une description, partage sa localisation GPS et joint une photo.
3. Il soumet le signalement ; le système enregistre l'alerte.
4. Le coordinateur vérifie la validité du signalement.
5. Le statut évolue tout au long de l'intervention.

---

### 🚒 MS2 — Volunteer & Intervention Management
* **Responsable :** Étudiant 2
* **Stack :** Java / Spring Boot / H2
* **Objectif :** Gérer les ressources humaines (volontaires) et organiser les équipes chargées des interventions.

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC10** | Register Volunteer | Inscrire un nouveau volontaire sur la plateforme. |
| **UC11** | Manage Volunteer Profile | Modifier ses informations personnelles. |
| **UC12** | Manage Skills | Ajouter ou mettre à jour ses compétences (ex: *Secourisme, Conduite 4x4*). |
| **UC13** | Update Availability | Modifier son statut de disponibilité. |
| **UC14** | View Volunteers | Consulter l'annuaire et la disponibilité des volontaires. |
| **UC15** | Create Team | Créer une équipe d'intervention. |
| **UC16** | Assign Team Members | Affecter des volontaires disponibles à une équipe. |
| **UC17** | Create Intervention | Créer une fiche d'intervention liée à un sinistre. |
| **UC18** | Assign Team to Fire | Affecter une équipe opérationnelle à un incendie. |
| **UC19** | Track Intervention | Suivre l'avancement d'une intervention sur le terrain. |
| **UC20** | Complete Intervention | Clôturer une intervention une fois le feu maîtrisé. |

---

### 🌳 MS3 — Forest Management & Risk Assessment
* **Responsable :** Étudiant 3
* **Stack :** Java / Spring Boot / H2
* **Objectif :** Cartographier les zones forestières et prédire les zones à fort risque d'incendie.

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC21** | Add Forest | Enregistrer une nouvelle forêt dans le système. |
| **UC22** | Update Forest | Modifier les informations d'une forêt existante. |
| **UC23** | Manage Forest Zones | Découper et gérer les sous-zones forestières. |
| **UC24** | Manage Vegetation | Enregistrer les types de végétation et leur densité. |
| **UC25** | Record Environmental Data | Saisir les relevés météo (température, humidité, vitesse du vent). |
| **UC26** | View Environmental Data | Consulter l'historique des données environnementales. |
| **UC27** | Calculate Fire Risk | Calculer un indice de risque d'incendie. |
| **UC28** | Classify Risk Level | Classifier le risque : *Faible, Moyen, Élevé* ou *Critique*. |
| **UC29** | View Risk Map | Visualiser cartographiquement les zones selon leur niveau de risque. |
| **UC30** | View Risk History | Consulter l'historique des évaluations de risque. |

---

### 🔧 MS4 — Equipment & Resource Management
* **Responsable :** Étudiant 4
* **Stack :** Java / Spring Boot / PostgreSQL
* **Objectif :** Gérer le parc d'équipements et de véhicules d'intervention, et piloter les affectations de ressources matérielles.

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC40** | Register Equipment | Enregistrer un nouvel équipement dans l'inventaire. |
| **UC41** | Update Equipment | Modifier les informations d'un équipement existant. |
| **UC42** | View Equipment List | Consulter l'inventaire complet des équipements. |
| **UC43** | Update Equipment Status | Modifier le statut d'un équipement (Disponible, En mission, En maintenance). |
| **UC44** | Register Vehicle | Enregistrer un nouveau véhicule d'intervention. |
| **UC45** | Update Vehicle | Modifier les informations d'un véhicule. |
| **UC46** | View Vehicle Fleet | Consulter la flotte de véhicules et leur disponibilité. |
| **UC47** | Update Vehicle Status | Modifier le statut d'un véhicule. |
| **UC48** | Assign Resource to Intervention | Affecter un équipement ou véhicule à une intervention. |
| **UC49** | Track Resource Assignment | Suivre l'état des affectations de ressources. |
| **UC50** | Return Resource | Marquer le retour d'une ressource après une intervention. |
| **UC51** | Create Maintenance Record | Enregistrer une opération de maintenance ou inspection. |
| **UC52** | View Maintenance History | Consulter l'historique de maintenance d'un équipement ou véhicule. |
| **UC53** | Detect Overdue Maintenance | Identifier les équipements dont la maintenance est en retard. |
| **UC54** | Filter Resources | Filtrer les ressources par type, statut, ou localisation. |

**Workflow type (MS4) :**
1. Le responsable logistique enregistre les équipements et véhicules disponibles.
2. Le coordinateur crée une intervention et consulte les ressources disponibles.
3. Il affecte un véhicule et des équipements à l'intervention.
4. MS4 publie `RESOURCE_ASSIGNED` → MS5 notifie les acteurs concernés.
5. Après l'intervention, les ressources sont retournées et inspectées.
6. Si un équipement dépasse sa date de maintenance, MS4 publie `MAINTENANCE_OVERDUE`.

---

### 🤖 MS5 — AI-Powered Notification & Event Management
* **Responsabilité :** Partagée (4 étudiants)
* **Stack :** Python 3.11+ / FastAPI / MongoDB / scikit-learn + Transformers
* **Objectif :** Centraliser les événements asynchrones via RabbitMQ et diffuser les alertes aux utilisateurs avec un pipeline d'intelligence artificielle.

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC31** | Receive Events | Écouter et consommer les événements depuis RabbitMQ. |
| **UC32** | AI Priority Scoring | Classifier automatiquement l'urgence d'une notification via ML. |
| **UC33** | NLP Summarization | Générer des résumés lisibles à partir des payloads d'événements bruts. |
| **UC34** | Anomaly Detection | Détecter les patterns inhabituels dans les flux d'événements. |
| **UC35** | Send Email | Envoyer des notifications par courrier électronique. |
| **UC36** | Send SMS | Envoyer des alertes critiques par SMS. |
| **UC37** | Notify Fire Report | Alerter les coordinateurs lors d'un nouveau signalement. |
| **UC38** | Notify High Risk | Alerter lorsqu'une zone forestière passe en risque élevé/critique. |
| **UC39** | Notify Volunteer Assignment | Informer un volontaire de son affectation à une mission. |
| **UC55** | Notify Resource Assignment | Alerter lors de l'affectation d'une ressource matérielle. |
| **UC56** | Notify Maintenance Overdue | Alerter le responsable logistique d'une maintenance en retard. |
| **UC57** | View AI Analytics | Consulter les statistiques IA (distribution des priorités, anomalies). |
| **UC58** | Track Notification Status | Suivre le statut d'envoi (*Envoyé, Échec, En attente*). |
| **UC59** | View Notification History | Consulter le journal des notifications envoyées. |

**Capacités IA de MS5 :**

| Module IA | Technologie | Description |
|---|---|---|
| Priority Scorer | scikit-learn (Random Forest) | Classification automatique de l'urgence selon le contexte |
| Event Summarizer | Hugging Face Transformers (BART) | Génération de messages lisibles à partir des données brutes |
| Anomaly Detector | scikit-learn (Isolation Forest) | Détection de pics de signalements, zones récurrentes |
| Intelligent Router | Scoring personnalisé | Sélection des destinataires et canaux selon le contexte |

**Événements RabbitMQ écoutés par MS5 :**
* `FIRE_REPORTED`
* `FIRE_STATUS_CHANGED`
* `HIGH_RISK_DETECTED`
* `VOLUNTEER_ASSIGNED`
* `INTERVENTION_COMPLETED`
* `RESOURCE_ASSIGNED`
* `MAINTENANCE_OVERDUE`

---

## 3. Diagramme global des Use Cases

```mermaid
flowchart LR
    %% Acteurs
    Citoyen(["👤 Citoyen"])
    Volontaire(["👨‍🚒 Volontaire"])
    Admin(["👨‍💼 Coordinateur / Admin"])
    Forestier(["🌲 Responsable forestier"])
    Logisticien(["🔧 Responsable logistique"])

    subgraph FFMS ["Forest Fire Management System"]
        subgraph MS1 ["MS1 — Fire Reporting"]
            UC_Rep["Signaler un incendie"]
            UC_GPS["Ajouter GPS et photos"]
            UC_ViewF["Consulter les signalements"]
            UC_Stat["Modifier le statut"]
        end

        subgraph MS2 ["MS2 — Volunteer & Intervention"]
            UC_Prof["Gérer son profil & disponibilités"]
            UC_Team["Créer des équipes"]
            UC_Assign["Affecter une équipe"]
            UC_Track["Suivre les interventions"]
        end

        subgraph MS3 ["MS3 — Forest & Risk"]
            UC_For["Gérer les forêts et zones"]
            UC_Env["Enregistrer données environnementales"]
            UC_Risk["Calculer & visualiser le risque"]
        end

        subgraph MS4 ["MS4 — Equipment & Resource"]
            UC_Equip["Gérer équipements & véhicules"]
            UC_ResAssign["Affecter ressources à intervention"]
            UC_Maint["Planifier la maintenance"]
        end

        subgraph MS5 ["MS5 — AI Notification & Events"]
            UC_Evt["Recevoir événements (RabbitMQ)"]
            UC_AI["Pipeline IA (Priorité, NLP, Anomalie)"]
            UC_Send["Envoyer Email / SMS"]
            UC_Hist["Consulter historique & analytics"]
        end
    end

    %% Relations Acteurs -> Use Cases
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
    Admin --> UC_Hist

    Forestier --> UC_For
    Forestier --> UC_Env
    Forestier --> UC_Risk

    Logisticien --> UC_Equip
    Logisticien --> UC_ResAssign
    Logisticien --> UC_Maint

    %% Relations inter-services
    MS1 -.->|Publie événements| UC_Evt
    MS2 -.->|Publie événements| UC_Evt
    MS3 -.->|Publie événements| UC_Evt
    MS4 -.->|Publie événements| UC_Evt
    UC_Evt --> UC_AI
    UC_AI --> UC_Send
```

---

## 4. Scénario complet d'intégration (Bout-en-bout)

Ce scénario démontre l'orchestration complète et la communication entre les cinq microservices :

1. **Déclaration (`MS1`) :** Un citoyen signale un départ de feu avec une photo et ses coordonnées GPS.
2. **Alerte IA (`MS5`) :** `MS1` publie `FIRE_REPORTED` sur RabbitMQ. `MS5` le consomme, applique le **scoring de priorité** (ML), génère un **résumé NLP** et détecte d'éventuelles **anomalies**. L'alerte est envoyée au coordinateur.
3. **Évaluation contextuelle (`MS3`) :** Le système croise les coordonnées GPS avec les données de `MS3` pour identifier la zone forestière concernée et son niveau de risque actuel.
4. **Organisation humaine (`MS2`) :** Le coordinateur sélectionne une équipe de volontaires disponibles et compétents, puis l'affecte à l'incendie.
5. **Affectation matérielle (`MS4`) :** Le coordinateur consulte les ressources disponibles et affecte un véhicule-citerne et des équipements de lutte à l'intervention.
6. **Notifications intelligentes (`MS5`) :** `MS2` émet `VOLUNTEER_ASSIGNED` et `MS4` émet `RESOURCE_ASSIGNED`. `MS5` applique le pipeline IA et envoie les ordres de mission par e-mail/SMS aux acteurs concernés.
7. **Intervention (`MS2`, `MS1`, `MS4`) :** L'équipe arrive sur place. Les statuts de l'intervention, de l'incendie et des ressources évoluent.
8. **Clôture (`MS5`) :** L'événement `INTERVENTION_COMPLETED` déclenche les notifications finales. Les ressources sont retournées dans MS4.
9. **Maintenance (`MS4`) :** Après intervention, les équipements sont inspectés. Si une maintenance est en retard, `MAINTENANCE_OVERDUE` est publié.

---

## 5. Diversité technologique de l'architecture

| Service | Langage | Framework | Base de données | Spécificité |
|---|---|---|---|---|
| MS1 | Java | Spring Boot | H2 | Microservice classique |
| MS2 | Java | Spring Boot | H2 | OpenFeign vers MS1 et MS4 |
| MS3 | Java | Spring Boot | H2 | Calcul de risque algorithmique |
| MS4 | Java | Spring Boot | PostgreSQL | Base relationnelle persistante |
| MS5 | Python | FastAPI | MongoDB | **Pipeline IA** (ML + NLP + Anomaly Detection) |

> Cette architecture polyglotte démontre la capacité des microservices à intégrer des technologies hétérogènes communicant via des protocoles standards (REST, AMQP).

---

## 6. Priorisation du développement (Roadmap)

| Niveau de priorité | Fonctionnalités clés |
| :--- | :--- |
| **🟢 Indispensable (MVP)** | Signalement d'incendie, coordonnées GPS, gestion des volontaires, création d'équipes, affectation, gestion des forêts, formule de calcul du risque, inventaire équipements/véhicules, notifications e-mail via RabbitMQ, pipeline IA de base. |
| **🟡 Avancée** | Carte interactive des risques et des feux, historique complet des états, filtres multicritères, tableau de bord statistique, envoi de SMS, analytics IA avancés, planification de maintenance prédictive. |
| **🔵 Bonus** | Intégration de capteurs IoT réels, consommation d'API météo externes en temps réel, détection automatique de fumée par IA, modèles prédictifs avancés, optimisation intelligente des affectations de ressources. |

---

## 7. Architecture Frontend & Conseil pour la soutenance

L'interface utilisateur est structurée autour d'**espaces métiers distincts** :

* **Espace Citoyen :** Formulaire de signalement rapide et suivi de ses propres alertes.
* **Espace Volontaire :** Tableau de bord personnel, gestion des disponibilités et consultation des missions assignées.
* **Espace Administrateur / Coordinateur :** Tour de contrôle centralisant les signalements, la constitution des équipes, le pilotage des interventions et l'affectation des ressources.
* **Espace Forestier :** Cartographie des forêts, saisie des relevés environnementaux et visualisation des indices de risque.
* **Espace Logistique :** Inventaire des équipements et véhicules, planification de maintenance, suivi des affectations.
* **Centre de Notifications IA :** Composant transverse permettant de visualiser les alertes en temps réel, l'historique des messages et les analytics IA (priorités, anomalies détectées).

> 💡 **Conseil de démonstration :** Présentez l'application en déroulant le **scénario complet de bout en bout** (*Détection → Évaluation du risque → Affectation humaine et matérielle → Intervention → Notification IA → Maintenance*) afin de prouver la cohérence fonctionnelle et technique de votre architecture microservices polyglotte.
