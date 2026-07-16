from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gemini_api_key: str = ""
    database_path: str = "data/explorer.db"
    history_path: str = "data/history.db"
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

settings = Settings()
