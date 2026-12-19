# Forest Fire Management System

Plateforme web distribuée dédiée à la gestion des signalements d'incendie, des volontaires, des interventions, des équipements et des ressources, ainsi qu'à l'évaluation des risques forestiers par l'intelligence artificielle.

Le projet repose sur une **architecture microservices polyglotte** composée de cinq microservices métier, d'un frontend Angular et d'une infrastructure de communication basée sur Spring Cloud Gateway, Eureka, Keycloak et RabbitMQ.

> **État du dépôt :** l'infrastructure (Eureka, API Gateway, observabilité) et le squelette Angular sont en place et fonctionnent. Les microservices MS1 à MS5 sont des squelettes : chacun expose uniquement `GET /api/hello`, enregistré dans Eureka et documenté par Swagger. Les entités et API métier décrites ci-dessous restent à implémenter.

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
AWD/
├── Backend/
│   ├── ms1-fire-reporting/            (Spring Boot, port 8081)
│   ├── ms2-volunteer-intervention/    (Spring Boot, port 8082)
│   ├── ms3-equipment-resource/        (Spring Boot, port 8083)
│   ├── ms4-notification/              (Spring Boot, port 8084)
│   ├── ms5-AI-risk-assessment/        (squelette Spring Boot, port 8085 + app Python/FastAPI non branchée)
│   └── infrastructure/
│       ├── discovery/                 (Eureka Server, port 8761)
│       ├── api-gateway/               (Spring Cloud Gateway, port 8080)
│       ├── monitoring/                (Prometheus + Grafana via Docker Compose)
│       └── keycloak/                  (non implémenté)
│
├── Frontend/
│   └── forest-fire-angular/           (Angular 18, port 4200)
│
├── Documentation/
│   └── Diagrams/
│
├── README.md
└── .gitignore
```

Il n'existe pas encore de `docker-compose.yml` global : RabbitMQ et Keycloak ne sont pas encore intégrés. Le seul fichier Compose actuel est `Backend/infrastructure/monitoring/docker-compose.yml`.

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

Versions retenues (alignées sur le projet du professeur) :

| Élément | Version |
|---|---|
| Java | 17 (Amazon Corretto 17 recommandé) |
| Spring Boot | 3.2.5 |
| Spring Cloud | 2023.0.3 |
| springdoc-openapi | 2.5.0 |
| Angular | 18 (Node.js 20) |
| Maven | 3.9+ |

## 7. API Gateway

Le gateway (`Backend/infrastructure/api-gateway`, port **8080**) est le point d'entrée unique. Il s'enregistre dans Eureka et route chaque préfixe vers le service correspondant avec répartition de charge (`lb://`). Le préfixe est retiré avant l'appel du service.

| Route | Service Eureka | Exemple |
|---|---|---|
| `/ms1/**` | `MS1-FIRE-REPORTING` | `GET http://localhost:8080/ms1/api/hello` |
| `/ms2/**` | `MS2-VOLUNTEER-INTERVENTION` | `GET http://localhost:8080/ms2/api/hello` |
| `/ms3/**` | `MS3-EQUIPMENT-RESOURCE` | `GET http://localhost:8080/ms3/api/hello` |
| `/ms4/**` | `MS4-NOTIFICATION` | `GET http://localhost:8080/ms4/api/hello` |
| `/ms5/**` | `MS5-AI-RISK-ASSESSMENT` | `GET http://localhost:8080/ms5/api/hello` |

- **Swagger unifié :** http://localhost:8080/swagger-ui.html, avec une liste déroulante contenant la documentation de chaque microservice. Les services utilisent `server.forward-headers-strategy=framework` afin que « Try it out » passe par le gateway.
- **CORS :** autorisé pour `http://localhost:4200` (Angular) et `http://localhost:8080` (Swagger).
- **Eureka :** http://localhost:8761.
- Pour tester la répartition de charge, lancer une seconde instance d'un service sur un autre port (`--server.port=9081`) : les deux instances apparaissent dans Eureka sous le même nom.

## 8. Observabilité

Chaque service Java (discovery, gateway, MS1 à MS5) expose Spring Boot Actuator :

- `/actuator/health` : état du service.
- `/actuator/prometheus` : métriques au format Prometheus. Le gateway exporte aussi les métriques par route (`spring_cloud_gateway_requests_*`).

Prometheus et Grafana sont décrits dans `Backend/infrastructure/monitoring/` :

```bash
cd Backend/infrastructure/monitoring
docker compose up -d
```

- Prometheus : http://localhost:9090 (Status > Targets : les 7 cibles doivent être `UP`).
- Grafana : http://localhost:3000 (`admin` / `admin`), tableau de bord « Forest Fire - Services » (services actifs, mémoire JVM, CPU, requêtes par seconde, temps de réponse, requêtes par route du gateway).

Docker doit être démarré, et les services doivent tourner sur l'hôte avant Prometheus (`host.docker.internal:<port>`).

**Sans Docker (Windows) :** Prometheus et Grafana s'exécutent aussi en versions portables (zip, sans droits administrateur) à partir de `%USERPROFILE%\tools\`. Après avoir démarré les services Java :

```powershell
powershell -ExecutionPolicy Bypass -File Backend\infrastructure\monitoring\local\start-local.ps1
```

Arrêt : `local\stop-local.ps1`. Le détail du téléchargement est dans `Backend/infrastructure/monitoring/README.md`.

## 9. Lancer le projet

Ordre de démarrage : Eureka, microservices, gateway, puis frontend.

```bash
# Backend : dans chaque dossier (discovery, ms1..ms5, api-gateway)
mvn clean package -DskipTests
java -jar target/*SNAPSHOT.jar

# Frontend
cd Frontend/forest-fire-angular
npm install
npm start          # http://localhost:4200
```

| Composant | URL |
|---|---|
| Frontend Angular | http://localhost:4200 |
| API Gateway | http://localhost:8080 |
| Swagger (tous les services) | http://localhost:8080/swagger-ui.html |
| Eureka | http://localhost:8761 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Le frontend appelle uniquement le gateway (`Frontend/forest-fire-angular/src/app/core/config/api.config.ts`) et jamais les ports internes des microservices. Son tableau de bord affiche l'état (`/actuator/health`) et le message `/api/hello` de chaque service.

Chaque module Maven est un projet indépendant, sans pom parent : dans l'IDE, ajouter chaque `pom.xml` comme projet Maven. Pour un nouveau microservice Java, reprendre les versions du tableau de la section 6.

### Réseau d'entreprise (proxy avec certificat)

Si Maven ou npm échouent avec une erreur de certificat (`PKIX path building failed`, `UNABLE_TO_GET_ISSUER_CERT_LOCALLY`) :

```bash
# Maven : utiliser le magasin de certificats Windows
export MAVEN_OPTS="-Djavax.net.ssl.trustStoreType=Windows-ROOT -Djavax.net.ssl.trustStore=NUL"

# npm : fournir un fichier PEM contenant les certificats racine
export NODE_EXTRA_CA_CERTS="C:/chemin/vers/win-roots.pem"
```

Après un changement de version ou si l'IDE signale des erreurs inattendues, faire un `mvn clean package` : des classes compilées par l'IDE peuvent rester dans `target/`.

## 10. Tester le projet

Une fois tout démarré (section 9, plus Prometheus/Grafana via `start-local.ps1` ou Docker Compose), le test se fait depuis le frontend et le gateway.

**Windows sans Docker :** démarrer Eureka et attendre `UP` sur http://localhost:8761/actuator/health, puis lancer MS1 à MS5 et le gateway (chacun avec `java -jar target/*SNAPSHOT.jar`), puis Prometheus/Grafana, puis `npm start`. Le `mvnw` de `discovery` télécharge Maven : hors ligne, utiliser `mvn` installé.

| Étape | Action | Résultat attendu |
|---|---|---|
| Frontend | Ouvrir http://localhost:4200 et parcourir les pages Incendies, Interventions, Équipements, Notifications, Forêts | Chaque page affiche l'état `UP` et le message hello du service (appels via le gateway uniquement) |
| Gateway | `curl http://localhost:8080/ms1/api/hello` (idem `ms2` à `ms5`) | HTTP 200 et `{"message":"Hello World from MSx ..."}` |
| Swagger | http://localhost:8080/swagger-ui.html, choisir un service dans la liste, « Try it out » sur `/api/hello` | Réponse 200 passant par le gateway |
| CORS | `curl -i -X OPTIONS http://localhost:8080/ms1/api/hello -H "Origin: http://localhost:4200" -H "Access-Control-Request-Method: GET"` | `Access-Control-Allow-Origin: http://localhost:4200` |
| Eureka | http://localhost:8761 | 6 instances : `API-GATEWAY` et `MS1` à `MS5` |
| Actuator | `curl http://localhost:<port>/actuator/health` (8761, 8080 à 8085), puis `/actuator/prometheus` et `/actuator/metrics` | `{"status":"UP"}` et métriques au format Prometheus |
| Prometheus | http://localhost:9090/targets (ou la requête `up`) | 7 cibles `UP` |
| Grafana | http://localhost:3000 (`admin` / `admin`), tableau de bord « Forest Fire - Services » ; générer du trafic en rappelant les endpoints hello | Les panneaux (services actifs, JVM, requêtes par seconde, requêtes par route) évoluent |
| Résilience | Arrêter un service (par exemple MS3) | Sa cible Prometheus passe `DOWN` après environ 10 s, `/ms3/api/hello` échoue, et son instance disparaît d'Eureka après expiration du lease |
| Répartition de charge | Lancer une seconde instance avec `--server.port=9081` | Deux instances sous le même nom dans Eureka, requêtes réparties |

Seul `GET /api/hello` existe pour l'instant : il n'y a pas encore d'endpoints métier à tester.

## 11. Limites connues

- Les microservices n'exposent que `GET /api/hello`. Les pages Angular par fonctionnalité (incendies, interventions, équipements, notifications, forêts) sont des pages de démonstration en attente des vraies API.
- Aucune sécurité (Keycloak / JWT) ni RabbitMQ n'est encore en place.
- MS5 contient deux parties non reliées : le squelette Spring Boot (port 8085, enregistré dans Eureka) et l'application Python FastAPI (`app/`, non enregistrée dans Eureka, dont les routeurs ne sont pas montés).
- La pile Prometheus/Grafana a été validée sans Docker (scripts `monitoring/local/`) ; la variante Docker Compose n'a pas encore été testée.
