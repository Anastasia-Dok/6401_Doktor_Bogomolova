from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Корень проекта: app/config.py → parent = app → parent = корень
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        secrets_dir="/run/secrets",  # Чтение секретов Docker
        extra="ignore",
    )
    postgres_user: str = "postgres"
    postgres_db: str = "rec_db"
    postgres_host: str = "db"
    postgres_port: int = 5432
    postgres_password: str  # Подтянется из /run/secrets/postgres_password

    jwt_secret: str         # Подтянется из /run/secrets/jwt_secret
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    debug: bool = False
    grpc_host: str = "grpc_service"
    grpc_port: int = 50051

    rabbitmq_user: str = "guest"
    rabbitmq_pass: str = "guest"  # Подтянется из /run/secrets/rabbitmq_pass
    rabbitmq_host: str = "rabbitmq"
    rabbitmq_exchange: str = "events"
    rabbitmq_queue: str = "notifications"
    rabbitmq_publish_timeout: float = 2.0

    @property
    def database_url(self) -> str:
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"

    @property
    def rabbitmq_url(self) -> str:
        return f"amqp://{self.rabbitmq_user}:{self.rabbitmq_pass}@{self.rabbitmq_host}:5672/"

settings = Settings()