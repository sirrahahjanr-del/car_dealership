from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path

class Setting(BaseSettings):
    db_url : str
    secret_key : str
    token_access_minutes : int
    token_refresh_days : int
    algorithm : str

    model_config = SettingsConfigDict(env_file=Path(__file__).parent / ".env")


setting = Setting()



