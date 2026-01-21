import os
from dotenv import load_dotenv

load_dotenv()


class DatabaseSettings:
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql+asyncpg://user:password@localhost/productdb"
    )

    @classmethod
    def get_database_url(cls) -> str:
        return cls.DATABASE_URL


class APISettings:
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    API_DEBUG: bool = os.getenv("API_DEBUG", "false").lower() == "true"

    @classmethod
    def get_host(cls) -> str:
        return cls.API_HOST

    @classmethod
    def get_port(cls) -> int:
        return cls.API_PORT

    @classmethod
    def is_debug(cls) -> bool:
        return cls.API_DEBUG
