import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    BACKEND_URL: str = "https://kairo-wy6s.onrender.com"
    ALLOWED_ORIGINS: str = "http://localhost:8000,http://localhost:5173,chrome-extension://*,https://kairo-wy6s.onrender.com,https://*.onrender.com"
    
    # Storage
    SQLITE_DB_PATH: str = "./backend/data/kairo.db"
    CHROMA_PERSIST_DIR: str = "./backend/data/chromadb"
    
    # Google OAuth & Workspace Settings
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "https://kairo-wy6s.onrender.com/api/auth/callback"
    
    # LLM Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.8-flash"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    
    # Agent Thresholds
    RAG_SIMILARITY_THRESHOLD: float = 0.80
    CRITIC_PASS_THRESHOLD: int = 85
    MAX_CRITIC_ROUNDS: int = 2
    
    # Mode: False enables live production LLM & Gmail actions whenever keys are configured
    DEMO_MODE: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
