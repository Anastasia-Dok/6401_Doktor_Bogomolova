# db.py
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base

BASE_DIR = Path(__file__).resolve().parent.parent


class DBSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        secrets_dir="/run/secrets",
        extra="ignore",
    )

    postgres_user: str = "postgres"
    postgres_db: str = "rec_db"
    postgres_host: str = "db"
    postgres_port: int = 5432
    postgres_password: str
    debug: bool = False

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


db_settings = DBSettings()

engine = create_engine(
    db_settings.database_url,
    echo=db_settings.debug,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Создает таблицы в базе данных."""
    Base.metadata.create_all(bind=engine)


def get_session():
    """Возвращает сессию для работы с БД."""
    return SessionLocal()
