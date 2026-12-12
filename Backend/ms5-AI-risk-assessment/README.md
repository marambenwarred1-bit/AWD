# MS3 — AI-Powered Forest Management & Risk Assessment

**Responsabilité :** Partagée entre les 4 étudiants (microservice IA de groupe)  
**Base de données :** MongoDB (`forest_db`)  
**Framework :** Python 3.11+ / FastAPI  
**IA Engine :** scikit-learn + numpy/pandas  

## Pourquoi une stack différente ?

MS3 utilise intentionnellement **Python/FastAPI** au lieu de Spring Boot pour :
1. **Diversité technologique** — démontrer la polyglottie dans une architecture microservices.
2. **Écosystème IA/ML** — Python est l'écosystème naturel pour les modèles de prédiction de risque.
3. **Traitement de données** — pandas/numpy sont optimisés pour l'analyse de données environnementales.

## Capacités IA

| Module IA | Description | Technologie |
|---|---|---|
| **Risk Predictor** | Prédiction ML du score de risque d'incendie à partir de facteurs environnementaux et de végétation | scikit-learn (Random Forest / Gradient Boosting) |
| **Environmental Analyzer** | Analyse des patterns environnementaux et détection d'anomalies (pics de température, sécheresse) | scikit-learn (Isolation Forest) + seuils statistiques |
| **Fire Weather Index (FWI)** | Calcul d'un indice météo-feu (inspiré du système canadien FWI) avec calibration locale | Algorithme + ML enhancement |

## Pipeline d'évaluation du risque

```
Données Env → ML Risk Prediction → FWI Calculation → Anomaly Detection → RiskAssessment
                                                                            ↓
                                                                   Publish HIGH_RISK_DETECTED
                                                                   (si score ≥ seuil)
```

## Structure du projet

```
ms3-forest-risk/
├── app/
│   ├── main.py
│   ├── api/routes/
│   │   ├── forests.py
│   │   ├── zones.py
│   │   ├── environmental.py
│   │   └── risk.py
│   ├── core/config.py
│   ├── models/forest.py
│   ├── services/ai/
│   │   ├── risk_predictor.py
│   │   ├── environmental_analyzer.py
│   │   └── fire_weather_index.py
│   ├── events/publisher.py
│   └── db/mongodb.py
├── ai_models/
├── tests/
├── requirements.txt
└── Dockerfile
```

## Événements publiés

- `HIGH_RISK_DETECTED` → routing key `risk.high` → consommé par MS5

## API REST

| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api/forests` | Créer une forêt |
| GET | `/api/forests` | Lister les forêts |
| GET | `/api/forests/{id}` | Détail d'une forêt |
| POST | `/api/forests/{id}/zones` | Créer une zone |
| GET | `/api/zones/{id}` | Détail d'une zone |
| POST | `/api/zones/{id}/vegetation` | Ajouter végétation |
| POST | `/api/environmental-data` | Enregistrer des mesures (+ analyse IA) |
| POST | `/api/risk-assessments/zones/{id}` | **Calculer le risque (pipeline IA)** |
| GET | `/api/risk-assessments/zones/{id}` | Historique des évaluations |
