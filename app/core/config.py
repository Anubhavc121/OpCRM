"""Application configuration"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    app_name: str = "Operations CRM"
    debug: bool = True
    database_url: str = "sqlite:///./ops_crm.db"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
