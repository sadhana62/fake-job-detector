from pydantic_settings import BaseSettings,SettingsConfigDict

class DatabaseSetting(BaseSettings):
    DATABASE_URL : str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )