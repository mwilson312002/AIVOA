from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = 'AIVOA'
    groq_api_key: str = ''
    groq_model: str = 'gemma2-9b-it'
    fallback_model: str = 'llama-3.3-70b-versatile'
    database_url: str = 'sqlite:///./aivoa.db'
    cors_origins: str = '*'

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
