from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    database_url: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",    # Sets file encoding [0.6.6]
        case_sensitive=False
    )


settings = Settings()
