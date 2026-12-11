# Forest Fire Management & Volunteer Coordination

Plateforme web de gestion des signalements d'incendie, des volontaires et interventions, des forêts et de l'évaluation des risques. Architecture microservices Spring Boot, frontend Angular et communication événementielle RabbitMQ.

> **État du dépôt :** structure initiale prête pour GitHub. Les dossiers Backend/Frontend sont des emplacements de projets à initialiser ; aucun service applicatif n'est présenté comme déjà implémenté.

## Répartition définitive

| Module | Domaine | Responsable |
|---|---|---|
| MS1 | Fire Reporting & Monitoring | Étudiant 1 |
| MS2 | Volunteer & Intervention Management | Étudiant 2 |
| MS3 | Forest Management & Risk Assessment | Étudiant 3 |
| MS5 | Notification & Event Management | Responsabilité partagée des trois étudiants |

**MS4 est retiré du périmètre courant.** Ne pas recréer MS4, ses endpoints, sa base ou ses événements sans décision explicite de l'équipe et validation de l'enseignant.

## Architecture en bref

- Angular communique avec le backend via l'API Gateway.
- Keycloak gère l'identité et les rôles.
- Eureka assure l'enregistrement et la découverte des services.
- Config Server centralise la configuration externe.
- MS1, MS2 et MS3 possèdent chacun leur domaine et leur base H2.
- MS5 consomme les événements RabbitMQ et gère l'historique et l'envoi des notifications.
- OpenFeign est utilisé pour les opérations nécessitant une réponse immédiate.
- Chaque microservice reste propriétaire de ses données ; aucun accès direct à la base d'un autre service.

Voir [`PROJECT.md`](PROJECT.md) et [`Documentation/Diagrams/ALL-DIAGRAMS-FINAL.md`](Documentation/Diagrams/ALL-DIAGRAMS-FINAL.md).

## Structure

```text
forest-fire-management/
├── Backend/
│   ├── ms1-fire-reporting/
│   ├── ms2-volunteer-intervention/
│   ├── ms3-forest-risk/
│   ├── ms5-notification/
│   └── infrastructure/
│       ├── api-gateway/
│       ├── discovery-server/
│       ├── config-server/
│       ├── keycloak/
│       └── docker-compose.yml
├── Frontend/forest-fire-angular/
├── Documentation/
│   ├── AI-Guides/
│   ├── Diagrams/
│   ├── Presentation/
│   └── Technical-Documentation/
├── PROJECT.md
├── README.md
└── .gitignore
```

## Prérequis

Git, Java (version LTS choisie par l'équipe), Maven, Node.js/npm compatibles avec Angular, Angular CLI, Docker et Docker Compose. Les versions doivent être fixées ensemble dans `Documentation/Technical-Documentation/decisions.md`.

## Infrastructure locale

Depuis `Backend/infrastructure` :

```bash
docker compose up -d
docker compose ps
```

Le Compose fourni démarre RabbitMQ et Keycloak en mode développement ; il ne démarre pas les microservices applicatifs.

Arrêt : `docker compose down`. Pour supprimer aussi les données locales : `docker compose down -v` (attention, les volumes seront effacés).

## Initialisation des applications

Initialiser chaque projet Spring Boot dans son dossier après validation des versions. Suivre les guides :
- `Documentation/AI-Guides/STUDENT-1-MS1.md`
- `Documentation/AI-Guides/STUDENT-2-MS2.md`
- `Documentation/AI-Guides/STUDENT-3-MS3.md`

Initialiser Angular dans `Frontend/forest-fire-angular/`.

## Workflow Git

1. `main` reste stable.
2. Une branche par tâche (`feature/ms1-create-fire-report`, `fix/ms2-assignment-validation`, `docs/update-contracts`).
3. Pull Request et revue avant fusion.
4. Les changements d'API, événements, modèles partagés et architecture nécessitent une revue collective.
5. Ne jamais committer `.env`, secrets, tokens ou données personnelles.

## Tests

Dans chaque projet Maven initialisé : `./mvnw test`. Dans Angular : `npm ci` puis `npm test`. N'exécuter et annoncer que les commandes correspondant aux projets réellement générés.
