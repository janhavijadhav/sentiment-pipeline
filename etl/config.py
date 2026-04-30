from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        extra="ignore",
        protected_namespaces=("settings_",),
    )

    postgres_user: str = "sentiment_user"
    postgres_password: str = "sentiment_pass"
    postgres_db: str = "sentiment_db"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    model_name: str = "cardiffnlp/twitter-roberta-base-sentiment-latest"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

@lru_cache
def get_settings() -> Settings:
    return Settings()
