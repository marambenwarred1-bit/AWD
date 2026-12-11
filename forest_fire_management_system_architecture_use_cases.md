# 🌲 Forest Fire Management System

**Forest Fire Management System** est une plateforme distribuée de gestion et de prévention des incendies de forêt. Son objectif est de permettre de signaler les incendies en temps réel, organiser les interventions des volontaires, surveiller les zones forestières et évaluer les risques d'incendie.

Fonctionnellement, l'architecture s'articule autour de **3 microservices métier principaux** et d'un **système commun événementiel de notifications**.

---

## 1. Les acteurs de l'application

Voici les quatre acteurs principaux qui interagissent avec la plateforme :

* **👤 Citoyen / Reporter** : Peut signaler un incendie, transmettre sa localisation GPS, joindre des photos et suivre l'état de son signalement.
* **👨‍🚒 Volontaire** : Peut gérer son profil, renseigner ses compétences, mettre à jour sa disponibilité et consulter ses ordres de mission / affectations.
* **👨‍💼 Coordinateur / Administrateur** : Supervise les signalements, gère les volontaires, constitue les équipes et pilote les interventions sur le terrain.
* **🌲 Responsable forestier** : Gère le référentiel des forêts, découpe les zones forestières, saisit les données environnementales et analyse les évaluations de risques.

---

## 2. Architecture des Microservices & Use Cases

### 🔥 MS1 — Fire Reporting & Monitoring
* **Responsable :** Étudiant 1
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

**Workflow type (MS2) :**
1. Le coordinateur consulte les signalements actifs et sélectionne un incendie.
2. Il vérifie la liste des volontaires disponibles.
3. Il sélectionne ou constitue une équipe adaptée selon les compétences requises.
4. Il affecte l'équipe à l'incendie ; les volontaires reçoivent immédiatement une notification.
5. L'équipe démarre l'intervention et le coordinateur suit son état jusqu'à sa clôture.

---

### 🌳 MS3 — Forest Management & Risk Assessment
* **Responsable :** Étudiant 3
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

**Workflow type (MS3) :**
1. Le responsable forestier enregistre une forêt et définit ses zones géographiques.
2. Il renseigne les caractéristiques de la végétation (inflammabilité, densité).
3. Le système enregistre les données environnementales (température, vent, humidité).
4. Le moteur calcule un indice de risque et classe la zone.
5. Si le risque atteint un seuil **Élevé** ou **Critique**, un événement est publié pour déclencher une alerte via **MS5**.

> ⚠️ **Note méthodologique :** Le calcul du risque doit s'appuyer sur une formule mathématique documentée. Si des données simulées sont utilisées pour la démonstration, cela doit être explicitement mentionné.

---

### 🔔 MS5 — Notification & Event Management
* **Responsable :** Responsabilité partagée (3 étudiants)
* **Objectif :** Centraliser les événements asynchrones via un broker de messages et diffuser les alertes aux utilisateurs concernés.

| ID | Use Case | Description |
| :--- | :--- | :--- |
| **UC31** | Receive Events | Écouter et consommer les événements depuis RabbitMQ. |
| **UC32** | Process Events | Analyser la charge utile (*payload*) et déterminer les destinataires. |
| **UC33** | Send Email | Envoyer des notifications par courrier électronique. |
| **UC34** | Send SMS | Envoyer des alertes critiques par SMS. |
| **UC35** | Notify Fire Report | Alerter les coordinateurs lors d'un nouveau signalement. |
| **UC36** | Notify High Risk | Alerter lorsqu'une zone forestière passe en risque élevé/critique. |
| **UC37** | Notify Volunteer Assignment | Informer un volontaire de son affectation à une mission. |
| **UC38** | Track Notification Status | Suivre le statut d'envoi (*Envoyé, Échec, En attente*). |
| **UC39** | View Notification History | Consulter le journal des notifications envoyées. |

**Événements RabbitMQ écoutés par MS5 :**
* `FIRE_REPORTED`
* `FIRE_STATUS_UPDATED`
* `HIGH_RISK_DETECTED`
* `VOLUNTEER_ASSIGNED`
* `INTERVENTION_COMPLETED`

---

## 3. Diagramme global des Use Cases

```mermaid
flowchart LR
    %% Acteurs
    Citoyen(["👤 Citoyen"])
    Volontaire(["👨‍🚒 Volontaire"])
    Admin(["👨‍💼 Coordinateur / Admin"])
    Forestier(["🌲 Responsable forestier"])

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

        subgraph MS5 ["MS5 — Notification & Events"]
            UC_Evt["Recevoir événements (RabbitMQ)"]
            UC_Send["Envoyer Email / SMS"]
            UC_Hist["Consulter historique notifications"]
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
    Admin --> UC_Hist

    Forestier --> UC_For
    Forestier --> UC_Env
    Forestier --> UC_Risk

    %% Relations inter-services
    MS1 -.->|Publie événements| UC_Evt
    MS2 -.->|Publie événements| UC_Evt
    MS3 -.->|Publie événements| UC_Evt
    UC_Evt --> UC_Send
```

---

## 4. Scénario complet d'intégration (Bout-en-bout)

Ce scénario démontre l'orchestration complète et la communication entre les quatre microservices :

1. **Déclaration (`MS1`) :** Un citoyen signale un départ de feu avec une photo et ses coordonnées GPS.
2. **Alerte initiale (`MS5`) :** `MS1` publie l'événement `FIRE_REPORTED` sur RabbitMQ. `MS5` le consomme et alerte immédiatement le coordinateur.
3. **Évaluation contextuelle (`MS3`) :** Le système croise les coordonnées GPS avec les données de `MS3` pour identifier la zone forestière concernée et son niveau de risque actuel.
4. **Organisation (`MS2`) :** Le coordinateur sélectionne une équipe de volontaires disponibles et compétents, puis l'affecte à l'incendie.
5. **Notification de mission (`MS5`) :** `MS2` émet `VOLUNTEER_ASSIGNED`. `MS5` envoie les ordres de mission par e-mail/SMS aux volontaires concernés.
6. **Intervention (`MS2` & `MS1`) :** L'équipe arrive sur place. Le statut de l'intervention et celui de l'incendie passent à *En cours*, puis *Maîtrisé*.
7. **Clôture (`MS5`) :** L'événement `INTERVENTION_COMPLETED` déclenche les notifications finales de clôture auprès du coordinateur et du citoyen ayant lancé l'alerte.

---

## 5. Priorisation du développement (Roadmap)

| Niveau de priorité | Fonctionnalités clés |
| :--- | :--- |
| **🟢 Indispensable (MVP)** | Signalement d'incendie, coordonnées GPS, gestion des volontaires, création d'équipes, affectation, gestion des forêts, formule de calcul du risque, notifications e-mail via RabbitMQ. |
| **🟡 Avancée** | Carte interactive des risques et des feux, historique complet des états, filtres multicritères, tableau de bord statistique, envoi de SMS. |
| **🔵 Bonus** | Intégration de capteurs IoT réels, consommation d'API météo externes en temps réel, détection automatique de fumée par IA, modèles prédictifs avancés. |

---

## 6. Architecture Frontend & Conseil pour la soutenance

Pour valoriser l'aspect intégré de la plateforme (et éviter l'effet « quatre applications CRUD indépendantes »), l'interface utilisateur doit être structurée autour d'**espaces métiers distincts** :

* **Espace Citoyen :** Formulaire de signalement rapide et suivi de ses propres alertes.
* **Espace Volontaire :** Tableau de bord personnel, gestion des disponibilités et consultation des missions assignées.
* **Espace Administrateur / Coordinateur :** Tour de contrôle centralisant les signalements, la constitution des équipes et le pilotage des interventions.
* **Espace Forestier :** Cartographie des forêts, saisie des relevés environnementaux et visualisation des indices de risque.
* **Centre de Notifications :** Composant transverse permettant de visualiser les alertes en temps réel et l'historique des messages émis par `MS5`.

> 💡 **Conseil de démonstration :** Présentez l'application en déroulant le **scénario complet de bout en bout** (*Détection $\rightarrow$ Évaluation du risque $\rightarrow$ Affectation $\rightarrow$ Intervention $\rightarrow$ Notification*) afin de prouver la cohérence fonctionnelle et technique de votre architecture microservices.