# Frontend Angular

Initialiser le projet Angular dans `forest-fire-angular/` après validation des versions Node/Angular. Le frontend appelle l'API Gateway et ne doit pas appeler directement les ports internes des microservices.

## Lancer

    cd forest-fire-angular
    npm install
    npm start        # http://localhost:4200

Le gateway (http://localhost:8080) doit tourner. L'URL est dans `src/app/core/config/api.config.ts`.
Si `npm install` échoue avec une erreur de certificat (proxy d'entreprise), définir `NODE_EXTRA_CA_CERTS` vers un fichier PEM des certificats racine.
