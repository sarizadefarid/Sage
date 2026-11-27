from unittest.mock import AsyncMock

from app.models.user import User
from app.services.user_services import get_or_create_user


async def test_creates_new_user_when_telegram_id_does_not_exist(db_session, monkeypatch):
    get_mock = AsyncMock(return_value=None)
    created = User(
        telegram_id=4101,
        username="new_user",
        first_name="New",
    )
    create_mock = AsyncMock(return_value=created)

    monkeypatch.setattr(
        "app.services.user_services.user_repositories.get_by_telegram_id",
        get_mock,
    )
    monkeypatch.setattr(
        "app.services.user_services.user_repositories.create_user",
        create_mock,
    )

    result = await get_or_create_user(
        4101,
        "new_user",
        "New",
        db_session,
    )

    assert result is created
    get_mock.assert_awaited_once_with(4101, db_session)
    create_mock.assert_awaited_once_with(4101, "new_user", "New", db_session)


async def test_returns_existing_user_without_creating_duplicate(db_session, monkeypatch):
    existing = User(
        telegram_id=4102,
        username="existing",
        first_name="Existing",
    )
    get_mock = AsyncMock(return_value=existing)
    create_mock = AsyncMock()

    monkeypatch.setattr(
        "app.services.user_services.user_repositories.get_by_telegram_id",
        get_mock,
    )
    monkeypatch.setattr(
        "app.services.user_services.user_repositories.create_user",
        create_mock,
    )

    result = await get_or_create_user(
        4102,
        "changed",
        "Changed",
        db_session,
    )

    assert result is existing
    get_mock.assert_awaited_once_with(4102, db_session)
    create_mock.assert_not_awaited()


async def test_handles_optional_username_and_first_name(db_session, monkeypatch):
    get_mock = AsyncMock(return_value=None)
    create_mock = AsyncMock(
        return_value=User(
            telegram_id=4103,
            username=None,
            first_name=None,
        )
    )

    monkeypatch.setattr(
        "app.services.user_services.user_repositories.get_by_telegram_id",
        get_mock,
    )
    monkeypatch.setattr(
        "app.services.user_services.user_repositories.create_user",
        create_mock,
    )

    result = await get_or_create_user(4103, None, None, db_session)

    assert result.username is None
    assert result.first_name is None
    create_mock.assert_awaited_once_with(4103, None, None, db_session)