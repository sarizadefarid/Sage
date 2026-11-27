from sqlalchemy import text


async def test_database_connection(test_engine):
    async with test_engine.connect() as connection:
        result = await connection.execute(text("SELECT current_database()"))

        assert result.scalar() == "sage_test_db"


async def test_database_executes_select_one(test_engine):
    async with test_engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))

        assert result.scalar_one() == 1


async def test_database_returns_successful_response(test_engine):
    async with test_engine.connect() as connection:
        result = await connection.execute(text("SELECT 1 AS response"))
        row = result.one()

        assert row.response == 1