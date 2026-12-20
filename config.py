import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

load_dotenv()


class DBSettings(BaseSettings):
    DB_URL: str = os.environ["DATABASE_URL"]

    @staticmethod
    def get_session() -> Session:
        engine = create_engine(DBSettings().DB_URL)
        return Session(engine)


class JWTSettings(BaseSettings):
    SECRET_KEY: str = os.environ["SECRET_KEY"]
    ALGORITHM: str = os.environ.get("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
    )