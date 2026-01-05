import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    CHROMA_DB_PATH: str = "./chroma_db"
    
    class Config:
        env_file = ".env"

settings = Settings()
