# MS5 — Notification, Alert & Mission Dispatch

**Responsable :** Étudiant 3  
**Base de données :** H2 (`notification_db`)  
**Framework :** Java / Spring Boot 3.x  

## Description

MS5 est un microservice classique (Java / Spring Boot) qui gère les alertes, les notifications et la communication des ordres de mission aux équipes. Il consomme les événements publiés par MS1, MS2, MS3 et MS4 via RabbitMQ, crée les alertes correspondantes et dispatch les notifications par e-mail/SMS.

## Fonctionnalités

| Fonctionnalité | Description |
|---|---|
| **Réception d'événements** | Consommation des événements RabbitMQ depuis MS1–MS4 |
| **Gestion des alertes** | Création, consultation et suivi des alertes |
| **Dispatch de missions** | Communication des ordres de mission aux équipes de volontaires |
| **Envoi de notifications** | Email et SMS via fournisseur configuré |
| **Suivi de livraison** | Historique des tentatives d'envoi et statuts |
| **Idempotence** | Déduplication par `eventId` |

## Entités

| Entité | Description |
|---|---|
| `Alert` | Alerte créée à partir d'un événement métier |
| `Notification` | Notification envoyée à un utilisateur |
| `NotificationRecipient` | Destinataire d'une notification |
| `NotificationHistory` | Historique des tentatives d'envoi |

## Événements consommés

- `FIRE_REPORTED` (MS1)
- `FIRE_STATUS_CHANGED` (MS1)
- `VOLUNTEER_ASSIGNED` (MS2)
- `INTERVENTION_COMPLETED` (MS2)
- `HIGH_RISK_DETECTED` (MS3)
- `RESOURCE_ASSIGNED` (MS4)
- `MAINTENANCE_OVERDUE` (MS4)

## Structure des packages

```
com.project.notification/
├── controller/     ← Endpoints REST
├── service/        ← Logique métier (alertes, notifications)
├── repository/     ← Accès H2
├── entity/         ← Entités JPA
├── dto/request/    ← DTO d'entrée
├── dto/response/   ← DTO de sortie
├── mapper/         ← Conversion DTO ↔ entité
├── consumer/       ← Consommateurs RabbitMQ
├── messaging/      ← Traitement des messages
├── provider/       ← Fournisseurs Email/SMS
├── config/         ← Configuration Spring
└── exception/      ← Gestion d'erreurs
```

## API REST

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/api/notifications` | Lister les notifications |
| GET | `/api/notifications/{id}` | Détail d'une notification |
| GET | `/api/notifications/history` | Historique de livraison |
| GET | `/api/alerts` | Lister les alertes |
| GET | `/api/alerts/{id}` | Détail d'une alerte |
| PATCH | `/api/alerts/{id}/acknowledge` | Acquitter une alerte |
