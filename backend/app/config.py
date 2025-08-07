from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "AdminPanelX"
    admin_secret_key: str = "admin_secret_key"
    database_url: str = "sqlite:///./adminpanelx.db"
    
    class Config:
        env_file = ".env"

settings = Settings()