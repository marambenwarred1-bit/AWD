"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # MongoDB
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "forest_db"

    # RabbitMQ
    rabbitmq_url: str = "amqp://forest_dev:change_me_local@localhost:5672/"
    rabbitmq_exchange: str = "forest.events"

    # Keycloak / JWT
    keycloak_url: str = "http://localhost:8080"
    keycloak_realm: str = "forest-fire"
    jwt_audience: str = "forest-fire-client"

    # Eureka
    eureka_url: str = "http://localhost:8761/eureka"
    service_name: str = "ms3-forest-risk"
    service_port: int = 8083

    # AI Model paths
    risk_model_path: str = "ai_models/risk_model.pkl"
    vegetation_model_path: str = "ai_models/vegetation_model.pkl"
    fwi_model_path: str = "ai_models/fwi_model.pkl"

    # Risk thresholds
    risk_high_threshold: float = 70.0
    risk_critical_threshold: float = 85.0

    class Config:
        env_file = ".env"


settings = Settings()
