from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
# parents[0] = database
# parents[1] = app
# parents[2] = shipments_api  ← aquí está tu .env

ENV_FILE = BASE_DIR / ".env"

class DatabaseSettings(BaseSettings):
    POSTGRES_SERVER : str
    POSTGRES_PORT : int
    POSTGRES_USER :str
    POSTGRES_PASSWORD :str
    POSTGRES_DB :str

    model_config = SettingsConfigDict(
        env_file = str(ENV_FILE),
        env_ignore_empty = True,
        extra = "ignore",
    )

settings = DatabaseSettings()
print(settings.POSTGRES_USER)
print(settings.POSTGRES_PASSWORD)