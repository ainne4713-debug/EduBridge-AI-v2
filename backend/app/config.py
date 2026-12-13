from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8136
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./studio.db"
    CORS_ORIGINS: str = "http://localhost:3036,http://127.0.0.1:3036"

    model_config = {"env_file":".env", "extra":"ignore"}

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]


settings = Settings()

