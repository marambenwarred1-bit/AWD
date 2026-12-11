# Index des contrats API et événements

Les routes initiales et enveloppes sont détaillées dans `PROJECT.md`, sections 6 à 8.

## Appels synchrones
- MS1 → MS3 : `GET /internal/zones/{zoneId}`
- MS2 → MS1 : `GET /internal/fires/{fireReportId}/existence`

## Événements
- MS1 : `FIRE_REPORTED`, `FIRE_STATUS_CHANGED`
- MS2 : `VOLUNTEER_ASSIGNED`, `INTERVENTION_COMPLETED`
- MS3 : `HIGH_RISK_DETECTED`
- MS5 : consommateur partagé des événements métier

Tout changement de contrat nécessite revue par les services concernés. Aucun endpoint ou événement MS4 n'est dans le périmètre courant.
