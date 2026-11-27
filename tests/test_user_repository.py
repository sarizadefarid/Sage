import pytest
from sqlalchemy.exc import IntegrityError

from app.repositories.user_repositories import (
    create_user,
    get_by_telegram_id,
)
from app.models.user import User


async def test_create_user(db_session):
    user = await create_user(
        telegram_id=1001,
        username="sage_user",
        first_name="Sage",
        db=db_session,
    )

    assert user.id is not None
    assert user.telegram_id == 1001
    assert user.username == "sage_user"
    assert user.first_name == "Sage"


async def test_find_existing_user_by_telegram_id(db_session):
    created = await create_user(1002, "existing", "Existing", db_session)

    found = await get_by_telegram_id(1002, db_session)

    assert found is not None
    assert found.id == created.id
    assert found.username == "existing"


async def test_find_missing_user_returns_none(db_session):
    found = await get_by_telegram_id(999999999, db_session)

    assert found is None


@pytest.mark.parametrize(
    ("username", "first_name"),
    [(None, None), (None, "Adi"), ("username_only", None)],
)
async def test_create_user_supports_optional_fields(db_session, username, first_name):
    user = await create_user(2000, username, first_name, db_session)

    assert user.username == username
    assert user.first_name == first_name


async def test_telegram_id_must_be_unique(db_session):
    await create_user(3000, "first", "First", db_session)

    with pytest.raises(IntegrityError):
        await create_user(3000, "second", "Second", db_session)