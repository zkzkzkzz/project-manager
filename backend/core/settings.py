from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "Project manager API"
    API_V1_STR: str = "/api/v1"

    JWT_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    DATABASE_URL: str

    S3_BUCKET_NAME: str

    AWS_ACCESS_KEY_ID: str  # No more Optional!
    AWS_SECRET_ACCESS_KEY: str  # No more Optional!
    AWS_S3_ENDPOINT_URL: str  # No more Optional!
    AWS_REGION: str = "eu-west-3"  # Has default, so it's okay

    PUBLIC_S3_HOST: Optional[str] = None


settings = Settings()
