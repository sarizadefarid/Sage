import os
from urllib.parse import urlsplit, urlunsplit

import pytest
import pytest_asyncio
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.database import Base
from app.models.chat_message import ChatMessage
from app.models.user import User

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _test_database_url() -> str:
    main_url = os.getenv("DATABASE_URL")
    test_url = os.getenv("TEST_DATABASE_URL")

    if not main_url:
        raise RuntimeError("DATABASE_URL tapilmadi")
    if not test_url:
        raise RuntimeError("TEST_DATABASE_URL tapilmadi")

    parsed_main = urlsplit(main_url)
    parsed_test = urlsplit(test_url)
    main_database = parsed_main.path.rsplit("/", 1)[-1]
    test_database = parsed_test.path.rsplit("/", 1)[-1]

    if test_database == main_database:
        test_database = "sage_test_db"
        test_url = urlunsplit(
            (
                parsed_test.scheme,
                parsed_test.netloc,
                f"/{test_database}",
                parsed_test.query,
                parsed_test.fragment,
            )
        )

    if test_database != "sage_test_db":
        raise RuntimeError("Testler yalniz sage_test_db bazasina baglanmalidir")

    return test_url


TEST_DATABASE_URL = _test_database_url()


@pytest_asyncio.fixture
async def test_engine() -> AsyncEngine:
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        pool_pre_ping=True,
    )
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine: AsyncEngine):
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with session_factory() as session:
        yield session
        await session.rollback()

    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
