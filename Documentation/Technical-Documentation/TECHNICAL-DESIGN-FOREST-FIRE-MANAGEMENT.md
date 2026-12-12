# Forest Fire Management System
## Document technique de conception

**Version :** 1.0  
**Statut :** document de conception pour le dépôt GitHub  
**Périmètre retenu :** MS1, MS2, MS3 et MS5  
**Répartition :** MS1, MS2 et MS3 sont individuels ; MS5 est développé collectivement.  
**Exclusion explicite :** aucun MS4 n'est prévu dans cette architecture.

> Ce document formalise la conception cible à partir des décisions de projet confirmées dans les échanges. Les endpoints, noms de tables et payloads sont des contrats proposés : l'équipe doit les synchroniser avec le code final. Les éléments non encore décidés sont signalés comme tels plutôt que présentés comme des faits.

---

# 1. Présentation du sujet

## 1.1 Contexte

Les incendies de forêt nécessitent une circulation rapide d'informations entre les personnes qui signalent un départ de feu, les coordinateurs, les volontaires et les responsables du suivi des zones forestières. Une information mal structurée ou dispersée complique le suivi des signalements, l'organisation des équipes, la supervision des interventions et l'identification des zones exposées.

## 1.2 Description du projet

**Forest Fire Management System** est une application web destinée à centraliser la gestion des signalements d'incendie, la coordination des volontaires et des interventions, la gestion des zones forestières et l'évaluation du risque, ainsi que l'envoi de notifications.

L'application est organisée en microservices indépendants :

- **MS1 — Fire Reporting & Monitoring :** signalements, localisation, images et suivi de statut.
- **MS2 — Volunteer & Intervention Management :** volontaires, compétences, disponibilités, équipes et interventions.
- **MS3 — Forest Management & Risk Assessment :** forêts, zones, végétation, données environnementales et évaluations de risque.
- **MS5 — Notification & Event Management :** traitement des événements et notifications ; responsabilité partagée par les trois membres.

Le frontend communique avec les services via une **API Gateway**. Les services se découvrent via **Eureka**. **Keycloak** assure l'authentification et la gestion des rôles avec des jetons JWT. Les appels synchrones entre services utilisent REST/OpenFeign et les échanges asynchrones utilisent RabbitMQ.

## 1.3 Problématique

Comment fournir une plateforme modulaire permettant de signaler et suivre les incendies, de coordonner les volontaires, de gérer les informations forestières et d'évaluer les risques, tout en assurant la séparation des responsabilités, la sécurité des accès et la communication fiable entre services ?

## 1.4 Objectifs

1. Permettre la création et le suivi de signalements géolocalisés.
2. Centraliser les informations nécessaires à la gestion des volontaires.
3. Faciliter la constitution des équipes et le suivi des interventions.
4. Structurer les informations relatives aux forêts et à leurs zones.
5. Enregistrer les données environnementales disponibles et produire une évaluation de risque explicable.
6. Notifier les acteurs concernés à partir d'événements métier.
7. Séparer les domaines métier et les bases de données.
8. Permettre le développement parallèle des microservices par les membres de l'équipe.

## 1.5 Périmètre et limites

Le périmètre comprend uniquement MS1, MS2, MS3 et MS5. MS5 est commun aux trois étudiants. **MS4 n'existe pas dans le découpage retenu.**

Le système peut enregistrer des mesures environnementales et calculer un score de risque à partir des données disponibles. Une intégration réelle de capteurs IoT, d'une API météo, d'un modèle prédictif ou d'une détection automatique par IA ne doit pas être annoncée comme réalisée tant qu'elle n'a pas été développée et testée. Les données de démonstration doivent être identifiées comme simulées ou saisies manuellement.

---

# 2. Acteurs et fonctionnalités

## 2.1 Citoyen / Reporter

Le citoyen signale un incendie potentiel.

Fonctionnalités :
- créer un signalement ;
- saisir un titre et une description ;
- fournir une position GPS ou une adresse ;
- joindre des photographies ;
- consulter les signalements qu'il est autorisé à consulter ;
- suivre le statut de ses signalements.

## 2.2 Volontaire

Le volontaire renseigne ses informations opérationnelles et consulte ses affectations.

Fonctionnalités :
- consulter et modifier son profil selon ses droits ;
- déclarer ses compétences ;
- mettre à jour sa disponibilité ;
- consulter ses affectations ;
- consulter les informations nécessaires à une intervention ;
- suivre l'état de ses interventions.

## 2.3 Coordinateur

Le coordinateur supervise les signalements et organise les interventions.

Fonctionnalités :
- consulter et filtrer les signalements ;
- vérifier un signalement ;
- faire évoluer le statut d'un signalement selon ses permissions ;
- consulter les volontaires, compétences et disponibilités ;
- créer des équipes et gérer leur composition ;
- créer une intervention et affecter une équipe ;
- suivre et clôturer une intervention.

## 2.4 Responsable forestier

Le responsable forestier administre les forêts et suit le niveau de risque.

Fonctionnalités :
- créer et modifier une forêt ;
- gérer les zones d'une forêt ;
- renseigner les caractéristiques de la végétation ;
- enregistrer des données environnementales ;
- lancer ou consulter une évaluation de risque ;
- consulter l'historique des évaluations.

## 2.5 Administrateur

L'administrateur gère les paramètres et les accès de la plateforme selon les permissions configurées dans Keycloak.

Fonctionnalités possibles :
- administrer les utilisateurs et les rôles dans Keycloak ;
- superviser le fonctionnement des services ;
- consulter les informations d'administration autorisées.

L'administrateur ne doit pas contourner les règles métier ni accéder directement aux bases des autres services.

## 2.6 Matrice acteurs / fonctionnalités

| Fonctionnalité | Citoyen | Volontaire | Coordinateur | Responsable forestier | Administrateur |
|---|---:|---:|---:|---:|---:|
| Créer un signalement | Oui | Selon politique | Oui | — | Selon politique |
| Suivre ses signalements | Oui | — | Oui | — | Selon politique |
| Gérer le statut d'un signalement | — | — | Oui | — | Selon politique |
| Gérer son profil volontaire | — | Oui | Selon politique | — | Selon politique |
| Gérer compétences/disponibilités | — | Oui | Consultation/gestion | — | Selon politique |
| Créer une équipe | — | — | Oui | — | Selon politique |
| Affecter une équipe | — | — | Oui | — | Selon politique |
| Gérer forêts et zones | — | — | Consultation éventuelle | Oui | Selon politique |
| Saisir des données environnementales | — | — | — | Oui | Selon politique |
| Consulter/calculer le risque | — | — | Consultation éventuelle | Oui | Selon politique |
| Consulter ses notifications | Oui | Oui | Oui | Oui | Selon politique |

Les droits exacts doivent être matérialisés par des rôles/permissions et vérifiés côté backend.

---

# 3. Découpage en microservices

## 3.1 Vue synthétique

| Service | Nom | Responsable | Données propriétaires |
|---|---|---|---|
| MS1 | Fire Reporting & Monitoring | Étudiant 1 | Signalements, positions, images, historique des statuts |
| MS2 | Volunteer & Intervention Management | Étudiant 2 | Volontaires, compétences, équipes, membres, interventions |
| MS3 | Forest Management & Risk Assessment | Étudiant 3 | Forêts, zones, végétation, mesures, évaluations |
| MS5 | Notification & Event Management | Collectif | Notifications, destinataires nécessaires, tentatives, événements traités |

## 3.2 Principe de séparation

Chaque service :
- possède son modèle métier ;
- possède sa base de données ;
- expose ses fonctionnalités par API ;
- publie les événements dont il est propriétaire ;
- ne lit ni ne modifie directement les tables d'un autre service.

Un identifiant appartenant à un autre service est conservé comme référence externe. Il ne crée pas de relation SQL inter-base.

## 3.3 MS1 — Fire Reporting & Monitoring

**Mission :** gérer le cycle de vie des signalements d'incendie.

Responsabilités :
- créer et consulter les signalements ;
- gérer les coordonnées et adresses ;
- référencer les images ;
- gérer les statuts ;
- conserver l'historique des changements ;
- publier les événements de signalement et de changement de statut.

Limites :
- ne gère pas les volontaires, les équipes ou les interventions ;
- ne possède pas les données forestières ;
- ne calcule pas le risque forestier ;
- n'envoie pas directement les e-mails/SMS.

## 3.4 MS2 — Volunteer & Intervention Management

**Mission :** gérer les volontaires et organiser les interventions.

Responsabilités :
- gérer les profils des volontaires ;
- gérer les compétences et disponibilités ;
- créer les équipes et gérer leurs membres ;
- créer, affecter et suivre les interventions ;
- référencer le `fireReportId` de MS1 ;
- vérifier un signalement auprès de MS1 par API si nécessaire ;
- publier les événements d'affectation et de clôture.

Limites :
- ne modifie pas directement les données de MS1 ;
- ne possède pas les données des forêts et des risques ;
- n'envoie pas directement les e-mails/SMS.

## 3.5 MS3 — Forest Management & Risk Assessment

**Mission :** gérer les informations forestières et évaluer le niveau de risque.

Responsabilités :
- gérer les forêts et leurs zones ;
- gérer les informations de végétation ;
- enregistrer les données environnementales ;
- calculer et historiser les évaluations ;
- classifier les niveaux de risque ;
- publier un événement lorsqu'un seuil d'alerte est atteint.

Limites :
- ne gère pas les signalements ;
- ne gère pas les volontaires ou les interventions ;
- n'envoie pas directement les e-mails/SMS ;
- ne prétend pas disposer de données météo temps réel sans intégration effective.

## 3.6 MS5 — Notification & Event Management (collectif)

**Mission :** traiter les événements publiés par les services métier et produire les notifications correspondantes.

Responsabilités :
- consommer les événements RabbitMQ ;
- valider les messages ;
- déterminer les destinataires selon les règles définies ;
- créer les notifications ;
- envoyer les messages via un fournisseur configuré ;
- conserver le statut et l'historique des tentatives ;
- gérer les doublons et les erreurs de traitement.

Limites :
- ne devient pas propriétaire des données métier des autres services ;
- ne crée ni ne modifie les signalements, interventions ou évaluations ;
- ne garantit pas la disponibilité d'un fournisseur externe.

---

# 4. Données gérées par chaque service

Les tables ci-dessous sont une proposition de modèle relationnel. Les noms peuvent évoluer, mais la propriété des données doit rester inchangée.

## 4.1 MS1 — Base `fire_db`

| Table | Champs principaux | Description |
|---|---|---|
| `fire_reports` | `id`, `title`, `description`, `status`, `reporter_id`, `reported_at`, `updated_at` | Données principales du signalement |
| `fire_locations` | `id`, `fire_report_id`, `latitude`, `longitude`, `address` | Position du signalement |
| `fire_images` | `id`, `fire_report_id`, `image_url`, `storage_key`, `uploaded_at` | Références des images |
| `fire_status_history` | `id`, `fire_report_id`, `old_status`, `new_status`, `changed_by`, `changed_at`, `comment` | Historique des statuts |

Relations :
- `fire_reports` 1 — 1 `fire_locations` si une seule position principale est retenue ;
- `fire_reports` 1 — N `fire_images` ;
- `fire_reports` 1 — N `fire_status_history`.

Contraintes recommandées :
- latitude entre -90 et 90 ;
- longitude entre -180 et 180 ;
- statut défini par une énumération ;
- index sur `status` et `reported_at`.

Les fichiers image peuvent être stockés dans un stockage de fichiers/objets. Dans ce cas, la base conserve uniquement les métadonnées et la référence du fichier.

## 4.2 MS2 — Base `volunteer_db`

| Table | Champs principaux | Description |
|---|---|---|
| `volunteers` | `id`, `first_name`, `last_name`, `email`, `phone`, `availability_status`, `created_at` | Profil du volontaire |
| `skills` | `id`, `name`, `description` | Référentiel des compétences |
| `volunteer_skills` | `volunteer_id`, `skill_id`, `level` | Association volontaire-compétence |
| `teams` | `id`, `name`, `specialization`, `status`, `created_at` | Équipe |
| `team_members` | `id`, `team_id`, `volunteer_id`, `member_role`, `joined_at` | Composition de l'équipe |
| `interventions` | `id`, `fire_report_id`, `team_id`, `status`, `start_date`, `end_date`, `notes` | Intervention associée à un signalement |

Relations :
- `volunteers` N — N `skills` via `volunteer_skills` ;
- `teams` 1 — N `team_members` ;
- `volunteers` 1 — N `team_members` au fil du temps ;
- `teams` 1 — N `interventions` selon la règle métier retenue.

`fire_report_id` est une référence externe vers MS1, pas une clé étrangère vers `fire_db`.

Contraintes recommandées :
- e-mail unique ;
- unicité de `(volunteer_id, skill_id)` ;
- vérification de la disponibilité avant affectation ;
- cohérence des dates ;
- statuts définis par des énumérations.

## 4.3 MS3 — Base `forest_db`

| Table | Champs principaux | Description |
|---|---|---|
| `forests` | `id`, `name`, `region`, `area`, `forest_type`, `created_at` | Forêt |
| `forest_zones` | `id`, `forest_id`, `name`, `latitude`, `longitude`, `area` | Zone d'une forêt |
| `vegetation` | `id`, `zone_id`, `vegetation_type`, `density`, `description` | Caractéristiques de végétation |
| `environmental_data` | `id`, `zone_id`, `temperature`, `humidity`, `wind_speed`, `source`, `recorded_at` | Mesures environnementales |
| `risk_assessments` | `id`, `zone_id`, `risk_score`, `risk_level`, `formula_version`, `assessed_at` | Résultat d'une évaluation |

Relations :
- `forests` 1 — N `forest_zones` ;
- `forest_zones` 1 — N `vegetation` ;
- `forest_zones` 1 — N `environmental_data` ;
- `forest_zones` 1 — N `risk_assessments`.

Contraintes recommandées :
- superficie positive ;
- humidité entre 0 et 100 si exprimée en pourcentage ;
- coordonnées valides ;
- score dans une plage définie par l'algorithme ;
- conservation de la version de formule.

### Évaluation du risque

Le calcul doit être explicable et documenté. Exemple conceptuel :

`riskScore = f(temperature, humidity, windSpeed, vegetationDensity, ...)`

La formule, les unités, les coefficients et les seuils doivent être définis par l'équipe et justifiés. Les catégories possibles sont `LOW`, `MEDIUM`, `HIGH` et `CRITICAL`, à condition que leurs seuils soient documentés. Ne pas présenter ces seuils comme scientifiquement validés sans source ou calibration.

## 4.4 MS5 — Base `notification_db`

Le choix du moteur DB5 doit être confirmé collectivement. PostgreSQL convient à un modèle relationnel ; MongoDB peut convenir à un modèle documentaire. Le projet doit retenir une décision unique et la documenter.

| Table/collection | Champs principaux | Description |
|---|---|---|
| `notifications` | `id`, `event_id`, `event_type`, `title`, `message`, `channel`, `status`, `created_at` | Notification créée |
| `notification_recipients` | `id`, `notification_id`, `user_id`, `email`, `phone` | Destinataires et coordonnées utiles |
| `notification_history` | `id`, `notification_id`, `delivery_status`, `attempt_number`, `attempted_at`, `error_message` | Historique des tentatives |
| `processed_events` | `event_id`, `event_type`, `processed_at`, `processing_status` | Déduplication et suivi du traitement |

`user_id` est une référence d'identité. MS5 ne devient pas la base maîtresse des profils utilisateur.

---

# 5. Architecture globale

## 5.1 Diagramme global Mermaid

```mermaid
flowchart TB
    ACT["Acteurs<br/>Citoyen • Volontaire • Coordinateur • Responsable forestier"]
    FE["Frontend Angular"]
    KC["Keycloak<br/>Authentification • Utilisateurs • Rôles • JWT"]
    GW["Spring Cloud API Gateway"]
    EU["Eureka<br/>Service Discovery"]

    MS1["MS1 — Fire Reporting<br/>& Monitoring"]
    MS2["MS2 — Volunteer<br/>& Intervention"]
    MS3["MS3 — Forest Management<br/>& Risk Assessment"]
    MS5["MS5 — Notification<br/>& Event Management"]

    DB1[("fire_db")]
    DB2[("volunteer_db")]
    DB3[("forest_db")]
    DB5[("notification_db")]

    RMQ["RabbitMQ<br/>Exchanges • Queues • Routing"]
    EXT["Fournisseur externe<br/>Email / SMS"]

    ACT --> FE
    FE -->|"HTTPS / REST + JWT"| GW
    FE -.->|"Authentification"| KC
    GW -.->|"Vérification du jeton / identité"| KC

    GW --> MS1
    GW --> MS2
    GW --> MS3
    GW --> MS5

    MS1 --- DB1
    MS2 --- DB2
    MS3 --- DB3
    MS5 --- DB5

    GW -.->|"Découverte des instances"| EU
    MS1 -.->|"Enregistrement"| EU
    MS2 -.->|"Enregistrement"| EU
    MS3 -.->|"Enregistrement"| EU
    MS5 -.->|"Enregistrement"| EU

    MS2 -->|"REST / OpenFeign : vérifier un signalement"| MS1

    MS1 -->|"Événements métier"| RMQ
    MS2 -->|"Événements métier"| RMQ
    MS3 -->|"Événements métier"| RMQ
    RMQ -->|"Consommation asynchrone"| MS5

    MS5 -->|"Envoi"| EXT

    classDef actor fill:#f1f5f9,stroke:#64748b,color:#0f172a;
    classDef front fill:#dbeafe,stroke:#2563eb,color:#172554;
    classDef infra fill:#ede9fe,stroke:#7c3aed,color:#2e1065;
    classDef service fill:#dcfce7,stroke:#16a34a,color:#052e16;
    classDef db fill:#ffedd5,stroke:#ea580c,color:#431407;
    classDef external fill:#fce7f3,stroke:#db2777,color:#831843;

    class ACT actor;
    class FE front;
    class KC,GW,EU,RMQ infra;
    class MS1,MS2,MS3,MS5 service;
    class DB1,DB2,DB3,DB5 db;
    class EXT external;
```

## 5.2 Lecture du diagramme

1. Les acteurs utilisent l'application Angular.
2. Angular envoie les requêtes HTTP à l'API Gateway.
3. Keycloak authentifie les utilisateurs et fournit les jetons JWT.
4. La Gateway route les requêtes vers les microservices.
5. Eureka permet la découverte des instances.
6. Chaque microservice utilise exclusivement sa propre base.
7. MS2 peut appeler MS1 en REST/OpenFeign pour vérifier un signalement.
8. MS1, MS2 et MS3 publient des événements dans RabbitMQ.
9. MS5 consomme les événements et déclenche les notifications.
10. MS5 communique avec un fournisseur e-mail/SMS configuré.

## 5.3 API Gateway

La Gateway est le point d'entrée HTTP du frontend. Elle :
- route les requêtes vers les services ;
- applique les filtres communs ;
- transmet le contexte d'authentification ;
- centralise les règles transversales appropriées.

Elle ne doit pas contenir la logique métier des services.

## 5.4 Eureka

Chaque instance de microservice s'enregistre auprès d'Eureka. La Gateway et les clients internes peuvent utiliser la découverte de services selon la configuration. Eureka ne remplace ni l'API Gateway ni la sécurité.

## 5.5 Keycloak et JWT

Keycloak gère les utilisateurs, l'authentification et les rôles. Le frontend obtient un JWT et l'envoie dans les requêtes protégées. La Gateway et les microservices appliquent les contrôles configurés. Chaque service doit protéger ses opérations métier ; la présence d'un jeton valide ne signifie pas automatiquement que l'utilisateur a le droit d'effectuer toute action.

---

# 6. Interactions entre les services

## 6.1 Communication synchrone — REST / OpenFeign

Cas d'usage : création d'une intervention dans MS2.

1. Le coordinateur demande la création d'une intervention.
2. MS2 reçoit le `fireReportId`.
3. MS2 appelle l'endpoint de consultation de MS1 avec OpenFeign.
4. MS1 retourne le signalement ou une réponse `404`.
5. MS2 vérifie les règles métier et enregistre l'intervention.
6. MS2 retourne la réponse au frontend.

```mermaid
sequenceDiagram
    actor C as Coordinateur
    participant G as API Gateway
    participant S2 as MS2
    participant S1 as MS1
    participant D2 as volunteer_db

    C->>G: POST /api/interventions
    G->>S2: Requête avec JWT
    S2->>S1: GET /api/fires/{fireReportId}
    S1-->>S2: 200 FireReport ou 404
    S2->>D2: Enregistrer l'intervention
    D2-->>S2: Confirmation
    S2-->>G: 201 Created
    G-->>C: Réponse
```

Bonnes pratiques :
- définir des timeouts ;
- gérer les erreurs de connexion ;
- éviter les longues chaînes d'appels ;
- ne jamais accéder directement à la base d'un autre service ;
- ne transmettre que les données nécessaires.

## 6.2 Communication asynchrone — RabbitMQ

Cas d'usage : nouveau signalement.

```mermaid
sequenceDiagram
    actor R as Reporter
    participant S1 as MS1
    participant D1 as fire_db
    participant Q as RabbitMQ
    participant S5 as MS5
    participant P as Fournisseur Email/SMS

    R->>S1: POST /api/fires
    S1->>D1: Enregistrer le signalement
    D1-->>S1: Confirmation
    S1->>Q: Publier FIRE_REPORTED
    S1-->>R: 201 Created
    Q-->>S5: Livrer l'événement
    S5->>S5: Valider et dédupliquer
    S5->>P: Envoyer notification
    P-->>S5: Résultat
    S5->>S5: Enregistrer le statut
```

La création du signalement ne doit pas attendre la fin de l'envoi de la notification.

## 6.3 Format commun des événements

Exemple de contrat JSON :

```json
{
  "eventId": "uuid",
  "eventType": "FIRE_REPORTED",
  "eventVersion": 1,
  "occurredAt": "2026-12-12T09:30:00Z",
  "producer": "ms1-fire-reporting",
  "aggregateId": "fire-report-id",
  "correlationId": "request-or-workflow-id",
  "payload": {
    "fireReportId": "fire-report-id",
    "status": "REPORTED",
    "latitude": 36.8,
    "longitude": 10.2
  }
}
```

Les valeurs sont illustratives. Les champs communs ont les rôles suivants :
- `eventId` : identifiant unique utilisé pour la déduplication ;
- `eventType` : type de fait métier ;
- `eventVersion` : version du contrat ;
- `occurredAt` : date ISO 8601 ;
- `producer` : service émetteur ;
- `aggregateId` : identifiant de la ressource métier ;
- `correlationId` : identifiant de suivi d'un parcours distribué ;
- `payload` : données minimales nécessaires au consommateur.

## 6.4 Catalogue des événements

| Événement | Producteur | Consommateur | Déclencheur |
|---|---|---|---|
| `FIRE_REPORTED` | MS1 | MS5 | Nouveau signalement |
| `FIRE_STATUS_UPDATED` | MS1 | MS5 | Changement de statut |
| `HIGH_RISK_DETECTED` | MS3 | MS5 | Seuil de risque atteint |
| `VOLUNTEER_ASSIGNED` | MS2 | MS5 | Affectation d'un volontaire |
| `INTERVENTION_COMPLETED` | MS2 | MS5 | Clôture d'une intervention |

Les noms définitifs, exchanges, routing keys et queues doivent être définis dans un contrat partagé versionné.

## 6.5 Fiabilité des messages

Pour éviter qu'une transaction métier soit enregistrée sans que son événement soit publié, le **Transactional Outbox Pattern** est recommandé :
- enregistrer la donnée métier et l'événement à publier dans la même transaction locale ;
- publier ensuite l'événement vers RabbitMQ ;
- marquer l'événement comme publié après confirmation.

Dans MS5 :
- conserver les `eventId` traités ;
- rendre le traitement idempotent ;
- configurer les acknowledgements ;
- prévoir des retries ;
- utiliser une dead-letter queue pour les échecs persistants.

Ces mécanismes ne doivent être déclarés comme réalisés qu'après implémentation et tests.

---

# 7. Contrats REST proposés

Les routes publiques ci-dessous sont les routes logiques exposées via la Gateway. Les routes internes et règles de réécriture doivent être précisées dans sa configuration.

## 7.1 MS1 — Fire Reporting

| Méthode | Endpoint | Description | Réponses principales |
|---|---|---|---|
| POST | `/api/fires` | Créer un signalement | 201, 400, 401, 403 |
| GET | `/api/fires` | Lister/filtrer les signalements | 200, 401, 403 |
| GET | `/api/fires/{id}` | Détail d'un signalement | 200, 404 |
| PUT | `/api/fires/{id}` | Modifier les champs autorisés | 200, 400, 404 |
| PATCH | `/api/fires/{id}/status` | Modifier le statut | 200, 400, 403, 404 |
| POST | `/api/fires/{id}/images` | Ajouter une image | 201, 400, 404 |
| GET | `/api/fires/{id}/history` | Historique du statut | 200, 404 |

Exemple de création :

```json
{
  "title": "Smoke observed near forest area",
  "description": "Smoke visible from the road",
  "location": {
    "latitude": 36.8,
    "longitude": 10.2,
    "address": "Example location"
  }
}
```

## 7.2 MS2 — Volunteer & Intervention

| Méthode | Endpoint | Description | Réponses principales |
|---|---|---|---|
| POST | `/api/volunteers` | Créer un profil | 201, 400, 409 |
| GET | `/api/volunteers` | Rechercher des volontaires | 200 |
| GET | `/api/volunteers/{id}` | Détail d'un volontaire | 200, 404 |
| PUT | `/api/volunteers/{id}` | Modifier le profil | 200, 400, 404 |
| PATCH | `/api/volunteers/{id}/availability` | Modifier disponibilité | 200, 400, 404 |
| POST | `/api/teams` | Créer une équipe | 201, 400 |
| GET | `/api/teams` | Lister les équipes | 200 |
| POST | `/api/teams/{id}/members` | Ajouter un membre | 201, 404, 409 |
| POST | `/api/interventions` | Créer une intervention | 201, 400, 404 |
| POST | `/api/interventions/{id}/assign` | Affecter une équipe | 200, 404, 409 |
| PATCH | `/api/interventions/{id}/status` | Modifier le statut | 200, 400, 404 |

Exemple :

```json
{
  "fireReportId": "fire-report-id",
  "teamId": "team-id",
  "notes": "Initial response assignment"
}
```

MS2 vérifie le signalement auprès de MS1 avant l'enregistrement, selon la règle métier adoptée.

## 7.3 MS3 — Forest & Risk Assessment

| Méthode | Endpoint | Description | Réponses principales |
|---|---|---|---|
| POST | `/api/forests` | Créer une forêt | 201, 400 |
| GET | `/api/forests` | Lister les forêts | 200 |
| GET | `/api/forests/{id}` | Détail d'une forêt | 200, 404 |
| PUT | `/api/forests/{id}` | Modifier une forêt | 200, 404 |
| POST | `/api/forests/{id}/zones` | Créer une zone | 201, 404 |
| GET | `/api/zones/{id}` | Détail d'une zone | 200, 404 |
| POST | `/api/zones/{id}/vegetation` | Ajouter des données de végétation | 201, 404 |
| POST | `/api/zones/{id}/environmental-data` | Ajouter des mesures | 201, 400, 404 |
| POST | `/api/zones/{id}/risk-assessments` | Calculer une évaluation | 201, 400, 404 |
| GET | `/api/zones/{id}/risk-assessments` | Historique des risques | 200, 404 |

Exemple de mesure :

```json
{
  "temperature": 31.5,
  "humidity": 28,
  "windSpeed": 22,
  "source": "MANUAL"
}
```

Les unités doivent être fixées dans le contrat (par exemple °C et km/h) et utilisées de manière cohérente.

## 7.4 MS5 — Notification & Event Management

| Méthode | Endpoint | Description | Réponses principales |
|---|---|---|---|
| GET | `/api/notifications` | Lister les notifications accessibles | 200, 401, 403 |
| GET | `/api/notifications/{id}` | Détail d'une notification | 200, 404 |
| GET | `/api/notifications/history` | Historique des envois | 200, 401, 403 |
| GET | `/api/notifications/status/{id}` | Statut d'une notification | 200, 404 |

Les événements métier sont consommés via RabbitMQ, pas via des endpoints HTTP publics. Des endpoints d'administration ne doivent être ajoutés qu'en cas de besoin explicite.

## 7.5 Codes HTTP

| Code | Signification | Utilisation |
|---|---|---|
| 200 | OK | Lecture ou mise à jour réussie |
| 201 | Created | Ressource créée |
| 204 | No Content | Succès sans corps de réponse |
| 400 | Bad Request | Entrée invalide |
| 401 | Unauthorized | Jeton absent ou invalide |
| 403 | Forbidden | Permission insuffisante |
| 404 | Not Found | Ressource absente |
| 409 | Conflict | Conflit ou doublon métier |
| 422 | Unprocessable Entity | Règle métier non satisfaite, si retenu |
| 500 | Internal Server Error | Erreur inattendue |
| 502/503 | Bad Gateway/Service Unavailable | Dépendance indisponible |

Format d'erreur recommandé : `timestamp`, `status`, `error`, `message`, `path` et éventuellement `validationErrors`.

---

# 8. Sécurité et autorisations

## 8.1 Rôles proposés

| Rôle | Droits principaux |
|---|---|
| `CITIZEN` | Créer et suivre ses signalements |
| `VOLUNTEER` | Gérer les informations autorisées et consulter ses affectations |
| `COORDINATOR` | Gérer les signalements, équipes et interventions |
| `FOREST_MANAGER` | Gérer forêts, zones et évaluations |
| `ADMIN` | Administration transversale selon politique définie |

Les noms doivent être identiques dans Keycloak et dans les règles d'autorisation backend.

## 8.2 Règles de sécurité

- utiliser HTTPS dans les environnements déployés ;
- valider les entrées côté serveur ;
- vérifier les droits au niveau des endpoints et des ressources ;
- ne jamais stocker les mots de passe dans les bases métier ;
- limiter la taille et les types de fichiers téléversés ;
- externaliser les secrets ;
- restreindre CORS aux origines nécessaires ;
- ne jamais journaliser les mots de passe ou jetons ;
- protéger les endpoints d'administration et de diagnostic.

---

# 9. Technologies retenues et rôle

| Technologie | Utilisation |
|---|---|
| Angular | Frontend web |
| Java | Langage backend |
| Spring Boot | Développement des microservices |
| Spring Cloud Gateway | API Gateway |
| Eureka | Découverte des services |
| OpenFeign | Appels REST interservices |
| RabbitMQ | Messagerie asynchrone |
| Keycloak | Authentification et gestion des rôles |
| JWT | Jetons d'accès |
| H2 | Base légère possible pour développement/démonstration |
| PostgreSQL ou MongoDB | Choix à confirmer pour DB5 |
| Docker / Docker Compose | Environnement reproductible |
| Git / GitHub | Versionnement et collaboration |
| GitHub Projects | Suivi des tâches |
| Mermaid | Diagrammes versionnés dans Markdown |

**Persistance :** H2 convient à un développement ou à une démonstration légère. Si les données doivent survivre à la recréation des conteneurs et être conservées durablement, l'équipe doit choisir et configurer un stockage persistant adapté. Le moteur DB5 doit être décidé explicitement.

---

# 10. Organisation recommandée du dépôt Git

```text
forest-fire-management/
├── Backend/
│   ├── ms1-fire-reporting/
│   ├── ms2-volunteer-intervention/
│   ├── ms3-forest-risk/
│   ├── ms5-notification/
│   ├── api-gateway/
│   └── eureka-server/
├── Frontend/
│   └── forest-fire-ui/
├── Infrastructure/
│   ├── docker/
│   ├── keycloak/
│   ├── rabbitmq/
│   └── config/
├── Documentation/
│   ├── TECHNICAL-DESIGN.md
│   ├── USE-CASES.md
│   ├── Diagrams/
│   ├── Database/
│   ├── API-Contracts/
│   └── Student-Guides/
├── docker-compose.yml
├── .env.example
├── README.md
└── PROJECT.md
```

## 10.1 Branches

- `main` : version stable ;
- `develop` : intégration ;
- `feature/ms1-*` : développement MS1 ;
- `feature/ms2-*` : développement MS2 ;
- `feature/ms3-*` : développement MS3 ;
- `feature/ms5-*` : travail collectif MS5 ;
- `feature/frontend-*` : frontend ;
- `fix/*` : corrections.

## 10.2 Règles Git

- une tâche par branche ;
- commits courts et explicites ;
- Pull Request vers `develop` ;
- revue par un autre membre ;
- tests avant fusion ;
- fusion de `develop` vers `main` pour une version stable ;
- aucun secret ou fichier `.env` réel dans le dépôt.

GitHub Projects peut utiliser les états `Todo`, `In Progress`, `Review` et `Done`.

---

# 11. Structure interne recommandée d'un microservice

Exemple pour MS1 ; appliquer le même découpage aux autres services en adaptant les noms de packages.

```text
ms1-fire-reporting/
├── src/
│   ├── main/
│   │   ├── java/com/project/firereporting/
│   │   │   ├── controller/
│   │   │   ├── dto/
│   │   │   │   ├── request/
│   │   │   │   └── response/
│   │   │   ├── entity/
│   │   │   ├── repository/
│   │   │   ├── service/
│   │   │   ├── mapper/
│   │   │   ├── exception/
│   │   │   ├── config/
│   │   │   └── messaging/
│   │   │       └── publisher/
│   │   └── resources/
│   │       ├── application.yml
│   │       └── db/
│   └── test/
│       └── java/com/project/firereporting/
├── Dockerfile
├── pom.xml
└── README.md
```

Responsabilités des couches :
- `controller` : endpoints HTTP et validation d'entrée ;
- `dto` : contrats de requête et de réponse ;
- `entity` : objets de persistance ;
- `repository` : accès aux données du service ;
- `service` : logique métier ;
- `mapper` : conversion DTO/entité ;
- `exception` : erreurs métier et gestion centralisée ;
- `config` : configuration Spring ;
- `messaging` : publication ou consommation RabbitMQ.

La logique métier ne doit pas être placée dans les contrôleurs.

---

# 12. Déploiement et configuration

## 12.1 Services d'infrastructure

Docker Compose peut orchestrer :
- Keycloak ;
- Eureka ;
- API Gateway ;
- RabbitMQ ;
- MS1, MS2, MS3 et MS5 ;
- les bases de données retenues ;
- le frontend si souhaité.

## 12.2 Variables de configuration

Externaliser au minimum :
- ports ;
- URL Keycloak, realm et client ;
- URL Eureka ;
- hôte, port et identifiants RabbitMQ ;
- URL et identifiants des bases ;
- configuration du fournisseur e-mail/SMS ;
- secrets et clés.

Le fichier `.env.example` ne contient que des valeurs fictives. Les secrets réels restent hors Git.

## 12.3 Santé et observabilité

Chaque service devrait exposer des indicateurs de santé via Spring Boot Actuator :
- état de l'application ;
- état de la base ;
- état des dépendances essentielles ;
- logs structurés ;
- identifiant de corrélation pour suivre une requête ou un événement.

Les endpoints de diagnostic ne doivent pas être exposés publiquement sans protection.

---

# 13. Tests et critères d'acceptation

## 13.1 Tests MS1

- créer un signalement valide ;
- rejeter une requête invalide ;
- consulter un signalement existant et inexistant ;
- modifier le statut avec les droits nécessaires ;
- vérifier l'historique ;
- vérifier la publication des événements.

## 13.2 Tests MS2

- créer un volontaire ;
- gérer ses compétences ;
- modifier sa disponibilité ;
- créer une équipe ;
- refuser une affectation invalide ;
- vérifier un signalement via MS1 ;
- publier les événements d'affectation et de clôture.

## 13.3 Tests MS3

- créer une forêt et des zones ;
- valider les coordonnées ;
- enregistrer les données environnementales ;
- calculer le risque avec la formule documentée ;
- conserver la version de formule ;
- publier un événement lorsque le seuil configuré est atteint.

## 13.4 Tests MS5

- consommer les événements ;
- détecter un événement déjà traité ;
- créer une notification ;
- enregistrer l'historique ;
- gérer un échec du fournisseur ;
- tester les retries et la DLQ si implémentés.

## 13.5 Tests transverses

- authentification Keycloak ;
- refus d'un utilisateur sans rôle adéquat ;
- routage Gateway ;
- découverte Eureka ;
- appel OpenFeign MS2 vers MS1 ;
- publication et consommation RabbitMQ ;
- indépendance des bases ;
- scénario end-to-end.

## 13.6 Scénario de validation global

1. Un citoyen crée un signalement géolocalisé.
2. MS1 enregistre le signalement et publie `FIRE_REPORTED`.
3. MS5 consomme l'événement et crée une notification.
4. Le responsable forestier consulte ou calcule le risque d'une zone dans MS3.
5. MS3 publie `HIGH_RISK_DETECTED` si la règle configurée est satisfaite.
6. Le coordinateur consulte les volontaires dans MS2.
7. MS2 vérifie le signalement auprès de MS1.
8. MS2 crée l'intervention et affecte une équipe.
9. MS2 publie `VOLUNTEER_ASSIGNED`.
10. MS5 traite l'événement et notifie les destinataires.
11. Le coordinateur clôture l'intervention.
12. MS2 publie `INTERVENTION_COMPLETED` et MS5 conserve le résultat de notification.

---

# 14. Planning prévisionnel

| Phase | Travaux | Livrable |
|---|---|---|
| 1. Analyse | Besoins, acteurs, cas d'utilisation, périmètre | Spécification fonctionnelle |
| 2. Conception | Modèles, diagrammes, endpoints, événements | Dossier de conception |
| 3. Socle commun | Git, Docker, Gateway, Eureka, Keycloak, RabbitMQ | Infrastructure locale |
| 4. Développement métier | MS1, MS2, MS3 en parallèle | Services testables |
| 5. MS5 | Contrats d'événements et notifications | Service commun |
| 6. Frontend | Interfaces par rôle et intégration API | Application web |
| 7. Intégration | Tests REST, Feign, RabbitMQ et sécurité | Version intégrée |
| 8. Validation | Scénario complet, corrections, documentation | Version de démonstration |

Les dates et durées doivent être fixées selon le calendrier académique.

---

# 15. Risques et mesures de réduction

| Risque | Impact | Mesure |
|---|---|---|
| Contrats API divergents | Intégration bloquée | Définir et versionner les contrats tôt |
| Références interservices incohérentes | Erreurs métier | Revue commune des identifiants et DTO |
| Service distant indisponible | Opération échouée | Timeouts et gestion d'erreur |
| Événement dupliqué | Notification en double | Idempotence par `eventId` |
| Événement non traité | Notification manquante | Ack, retry et DLQ |
| Fournisseur externe indisponible | Notification retardée | Historique et nouvelle tentative |
| Secrets committés | Incident de sécurité | `.env.example` et secrets hors Git |
| Intégration tardive | Démonstration instable | Jalons et intégration continue |
| Données environnementales absentes | Évaluation incomplète | Données de test identifiées comme telles |

---

# 16. Répartition définitive de l'équipe

## Étudiant 1 — MS1 Fire Reporting & Monitoring

- concevoir DB1 ;
- développer entités, repositories et services métier ;
- développer les endpoints REST ;
- gérer les signalements, positions, images et statuts ;
- conserver l'historique ;
- publier `FIRE_REPORTED` et `FIRE_STATUS_UPDATED` ;
- écrire les tests MS1 ;
- présenter MS1 individuellement.

## Étudiant 2 — MS2 Volunteer & Intervention Management

- concevoir DB2 ;
- gérer volontaires, compétences et disponibilités ;
- gérer équipes et membres ;
- gérer interventions et affectations ;
- intégrer OpenFeign avec MS1 ;
- publier `VOLUNTEER_ASSIGNED` et `INTERVENTION_COMPLETED` ;
- écrire les tests MS2 ;
- présenter MS2 individuellement.

## Étudiant 3 — MS3 Forest Management & Risk Assessment

- concevoir DB3 ;
- gérer forêts, zones et végétation ;
- enregistrer les données environnementales ;
- documenter et implémenter la formule de risque ;
- historiser les évaluations ;
- publier `HIGH_RISK_DETECTED` ;
- écrire les tests MS3 ;
- présenter MS3 individuellement.

## Travail collectif — MS5 Notification & Event Management

Les trois membres participent à :
- définir le format commun des événements ;
- configurer RabbitMQ, exchanges, queues et routing keys ;
- développer le traitement des événements ;
- définir les règles de destinataires ;
- intégrer les fournisseurs e-mail/SMS ;
- gérer idempotence, erreurs, retries et historique ;
- réaliser les tests end-to-end.

Un seul membre présente MS5 au nom de l'équipe. Cette présentation ne transforme pas MS5 en responsabilité individuelle.

## Responsabilités transversales

Les éléments suivants sont coordonnés par toute l'équipe :
- conventions de code et contrats ;
- API Gateway, Eureka et Keycloak ;
- configuration Docker ;
- intégration frontend/backend ;
- sécurité et rôles ;
- tests d'intégration ;
- documentation et préparation de la soutenance.

---

# 17. Décisions à confirmer avant livraison

Les éléments suivants doivent être décidés explicitement et reportés dans le dépôt :

1. **DB5 :** PostgreSQL ou MongoDB.
2. **Persistance DB1–DB3 :** confirmer si H2 est réservé au développement/démonstration ou remplacé par un stockage persistant.
3. **Images :** stockage local, stockage objet ou autre solution ; documenter le choix.
4. **Risque :** formule, unités, coefficients et seuils.
5. **Données environnementales :** saisie manuelle, simulation, API externe ou capteurs réels.
6. **Notifications :** fournisseur e-mail et éventuel fournisseur SMS.
7. **Rôles Keycloak :** noms et permissions exacts.
8. **RabbitMQ :** exchanges, queues, routing keys et versions des événements.
9. **REST :** synchroniser les endpoints proposés avec les contrôleurs développés.
10. **Diagrammes UML :** aligner les diagrammes de classes définitifs sur les entités réellement implémentées.

---

# 18. Glossaire

| Terme | Définition |
|---|---|
| Microservice | Service autonome responsable d'un domaine métier |
| API Gateway | Point d'entrée HTTP et routeur des requêtes |
| Eureka | Registre de découverte des services |
| Keycloak | Serveur de gestion des identités et des accès |
| JWT | Jeton signé transportant des informations d'identité/autorisation |
| OpenFeign | Client déclaratif pour les appels HTTP |
| RabbitMQ | Message broker pour les échanges asynchrones |
| Exchange | Composant RabbitMQ qui route les messages |
| Queue | File contenant les messages à traiter |
| Event | Fait métier communiqué aux autres services |
| Idempotence | Traitement répété sans duplication de l'effet métier |
| Outbox | Mécanisme de publication coordonné avec une transaction locale |
| DLQ | Dead-letter queue, file des messages non traités normalement |
| Database per Service | Principe selon lequel chaque service possède ses données |

---

# 19. Conclusion

Forest Fire Management System est conçu comme une plateforme modulaire couvrant le signalement des incendies, la gestion des volontaires et des interventions, l'administration des zones forestières et l'évaluation du risque, ainsi que les notifications.

La séparation en MS1, MS2, MS3 et MS5 clarifie la propriété des données et les responsabilités. REST/OpenFeign répond aux besoins synchrones ; RabbitMQ assure la diffusion asynchrone des événements métier. La Gateway, Eureka et Keycloak constituent les composants d'infrastructure communs.

La qualité finale dépendra de contrats versionnés, de contrôles d'accès cohérents, de bases réellement indépendantes, d'un traitement fiable des événements et de tests couvrant les parcours complets.

**Périmètre final : MS1 + MS2 + MS3 + MS5 partagé. MS4 est exclu.**
