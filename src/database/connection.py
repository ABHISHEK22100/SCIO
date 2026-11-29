import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()


def get_engine():
    """
    Create and return a SQLAlchemy engine
    for the SCIO PostgreSQL database.
    """

    database_url = os.getenv("SCIO_DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "SCIO_DATABASE_URL environment variable is not set."
        )

    engine = create_engine(
        database_url,
        pool_pre_ping=True
    )

    return engine