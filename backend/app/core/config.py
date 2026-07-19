from pydantic_settings import BaseSettings,SettingsConfigDict

class DatabaseSetting(BaseSettings):
    DATABASE_URL : str
    DB_POOL_PRE_PING : bool
    DB_ECHO :  bool

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

databasesetting = DatabaseSetting()