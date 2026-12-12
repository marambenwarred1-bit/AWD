# MS5 — AI-Powered Notification & Event Management

**Responsabilité :** Partagée entre les 4 étudiants  
**Base de données :** MongoDB (`notification_db`)  
**Framework :** Python 3.11+ / FastAPI  
**AI Engine :** scikit-learn + Hugging Face Transformers  

## Pourquoi une stack différente ?

MS5 utilise intentionnellement **Python/FastAPI** au lieu de Spring Boot pour :
1. **Diversité technologique** — démontrer la polyglottie dans une architecture microservices.
2. **Écosystème IA/ML** — Python est l'écosystème naturel pour l'intégration de modèles d'intelligence artificielle.
3. **Performance asynchrone** — FastAPI avec `asyncio` est adapté au traitement événementiel à haute fréquence.

## Capacités IA

| Fonctionnalité IA | Description | Technologie |
|---|---|---|
| **Smart Priority Scoring** | Classification automatique de l'urgence des notifications selon le contexte de l'événement | scikit-learn (Random Forest / Gradient Boosting) |
| **NLP Event Summarization** | Génération de résumés lisibles à partir des payloads d'événements bruts | Hugging Face Transformers (BART / T5-small) |
| **Anomaly Detection** | Détection de patterns inhabituels (pic de signalements, zone récurrente…) | scikit-learn (Isolation Forest) |
| **Intelligent Routing** | Sélection automatique des destinataires et canaux selon le contexte (localisation, compétences, historique) | Modèle de scoring personnalisé |

## Structure du projet

```
ms5-notification/
├── app/
│   ├── main.py                  # Point d'entrée FastAPI
│   ├── api/routes/              # Endpoints REST
│   ├── core/                    # Configuration, sécurité
│   ├── models/                  # Modèles MongoDB (ODM)
│   ├── schemas/                 # Pydantic schemas (DTO)
│   ├── services/                # Logique métier
│   │   └── ai/                  # Modules IA
│   │       ├── priority_scorer.py
│   │       ├── event_summarizer.py
│   │       └── anomaly_detector.py
│   ├── consumers/               # Consommateurs RabbitMQ
│   ├── providers/               # Fournisseurs Email/SMS
│   └── db/                      # Connexion MongoDB
├── ai_models/                   # Modèles pré-entraînés sérialisés
├── tests/
├── requirements.txt
├── Dockerfile
└── README.md
```

## Événements consommés

- `FIRE_REPORTED` (MS1)
- `FIRE_STATUS_CHANGED` (MS1)
- `VOLUNTEER_ASSIGNED` (MS2)
- `INTERVENTION_COMPLETED` (MS2)
- `HIGH_RISK_DETECTED` (MS3)
- `RESOURCE_ASSIGNED` (MS4)
- `MAINTENANCE_OVERDUE` (MS4)

## API REST

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/api/notifications` | Lister les notifications |
| GET | `/api/notifications/{id}` | Détail d'une notification |
| GET | `/api/notifications/history` | Historique de livraison |
| GET | `/api/notifications/analytics` | Statistiques IA (priorités, anomalies) |
| POST | `/api/notifications/test` | Test d'envoi (protégé) |
