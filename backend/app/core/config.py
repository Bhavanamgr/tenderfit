from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings
from sqlalchemy import URL


class Settings(BaseSettings):
    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str
    postgres_host: str
    postgres_port: int
    jwt_secret_key: SecretStr = Field(min_length=32)
    access_token_minutes: int = 30
    max_session_hours: int = 8
    gemini_api_key: SecretStr
    gemini_model: str = Field(min_length=1)
    gemini_embedding_model: str = Field(min_length=1)
    ai_daily_limit: int = Field(default=50, ge=1)

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


settings = Settings()
