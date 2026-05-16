"""
Configuración central del proyecto.
Carga variables de entorno desde .env
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Base de datos (MySQL en Railway)
    DATABASE_URL: str = "mysql+pymysql://root:JOEfbeidqlTDwZQkdUlWGbgfUlUfCxPP@viaduct.proxy.rlwy.net:12687/consulta_ia_db"
    
    # IA
    IA_PROVIDER: str = "gemini"
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    
    # Seguridad
    MAX_PREGUNTA_LENGTH: int = 500
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
