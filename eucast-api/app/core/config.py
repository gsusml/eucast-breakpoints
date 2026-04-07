from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: Optional[str] = None 

    # Si no se proporciona DATABASE_URL, usar estas variables para construir la conexión local
    db_host: str
    db_port: int = 5433
    db_user: str
    db_password: str
    db_name: str

    groq_model: str = "openai/gpt-oss-120b" # modelo por defecto, se puede cambiar en el .env

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def get_db_dsn(self) -> str:
        # Si existe DATABASE_URL completa, usarla directamente
        if self.database_url:
            return self.database_url

        # Si no, construir DSN para acceder localmente al contenedor de postgres
        return (
            f"postgresql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


settings = Settings()
