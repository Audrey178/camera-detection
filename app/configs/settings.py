from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from pathlib import Path
import pytz
from typing import ClassVar

BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    DB_NAME: str = "mydb"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    REDIS_URL: str = "redis://localhost:6379"
    YOLO_MODEL_PATH: str = "yolo11n.pt"
    FIREBASE_CREDENTIALS_PATH: str = 'app/serviceAccountKey.json'
    CLOUD_NAME: str = "your_cloud_name"
    API_KEY: str = "your_api_key"
    API_SECRET:str = "your_api_secret"
    VIETNAM_TZ: ClassVar = pytz.timezone('Asia/Ho_Chi_Minh')

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env")

settings = Settings()


