import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    BACKEND_URL: str = "http://localhost:8000"
    ALLOWED_ORIGINS: str = "http://localhost:8000,http://localhost:5173,chrome-extension://*"
    
    # Storage
    SQLITE_DB_PATH: str = "./backend/data/kairo.db"
    CHROMA_PERSIST_DIR: str = "./backend/data/chromadb"
    
    # LLM Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    
    # Agent Thresholds
    RAG_SIMILARITY_THRESHOLD: float = 0.80
    CRITIC_PASS_THRESHOLD: int = 85
    MAX_CRITIC_ROUNDS: int = 2
    
    # Mode
    DEMO_MODE: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
