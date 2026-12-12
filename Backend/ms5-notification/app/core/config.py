"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # MongoDB
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "notification_db"

    # RabbitMQ
    rabbitmq_url: str = "amqp://forest_dev:change_me_local@localhost:5672/"
    rabbitmq_exchange: str = "forest.events"

    # Keycloak / JWT
    keycloak_url: str = "http://localhost:8080"
    keycloak_realm: str = "forest-fire"
    jwt_audience: str = "forest-fire-client"

    # Email provider
    smtp_host: str = "localhost"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""

    # AI settings
    ai_priority_model_path: str = "ai_models/priority_model.pkl"
    ai_summarizer_model: str = "facebook/bart-large-cnn"
    ai_anomaly_threshold: float = 0.85

    class Config:
        env_file = ".env"


settings = Settings()
