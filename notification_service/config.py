from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        secrets_dir="/run/secrets",  # <-- должно быть строго внутри SettingsConfigDict
        extra="ignore",
    )

    rabbitmq_user: str = "guest"
    rabbitmq_pass: str  # прочитается из /run/secrets/rabbitmq_pass
    rabbitmq_host: str = "rabbitmq"
    rabbitmq_port: int = 5672
    rabbitmq_exchange: str = "events"
    rabbitmq_queue: str = "notifications"

    ws_host: str = "0.0.0.0"
    ws_port: int = 8001

    @property
    def rabbitmq_url(self) -> str:
        return f"amqp://{self.rabbitmq_user}:{self.rabbitmq_pass}@{self.rabbitmq_host}:{self.rabbitmq_port}/"


settings = Settings()
