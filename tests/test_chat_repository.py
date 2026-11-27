from datetime import datetime, timedelta, timezone

from app.models.chat_message import ChatMessage
from app.models.user import User
from app.repositories import chat_repositories


async def _create_user(db_session, telegram_id=5001):
    user = User(
        telegram_id=telegram_id,
        username="chat_user",
        first_name="Chat",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


async def test_save_chat_message(db_session):
    user = await _create_user(db_session)

    message = await chat_repositories.save_message(
        user_id=user.id,
        role="user",
        content="Salam",
        db=db_session,
    )

    assert message.id is not None
    assert message.user_id == user.id
    assert message.role == "user"
    assert message.content == "Salam"


async def test_find_messages_by_user_id(db_session):
    user = await _create_user(db_session)
    await chat_repositories.save_message(user.id, "user", "Birinci", db_session)
    await chat_repositories.save_message(user.id, "assistant", "Ikinci", db_session)

    messages = await chat_repositories.find_by_user_id(user.id, db_session)

    assert len(messages) == 2
    assert [message.content for message in messages] == ["Birinci", "Ikinci"]


async def test_returns_latest_20_messages(db_session):
    user = await _create_user(db_session)
    base_time = datetime.now(timezone.utc)

    for index in range(25):
        message = ChatMessage(
            user_id=user.id,
            role="user",
            content=f"Mesaj {index}",
            created_at=base_time + timedelta(seconds=index),
        )
        db_session.add(message)
    await db_session.commit()

    messages = await chat_repositories.find_by_user_id(user.id, db_session)

    assert len(messages) == 20
    assert [message.content for message in messages] == [
        f"Mesaj {index}" for index in range(5, 25)
    ]


async def test_messages_are_in_chronological_order(db_session):
    user = await _create_user(db_session)
    base_time = datetime.now(timezone.utc)

    for index, content in enumerate(("Uc", "Bir", "Iki")):
        db_session.add(
            ChatMessage(
                user_id=user.id,
                role="user",
                content=content,
                created_at=base_time + timedelta(seconds=index),
            )
        )
    await db_session.commit()

    messages = await chat_repositories.find_by_user_id(user.id, db_session)

    assert [message.content for message in messages] == ["Uc", "Bir", "Iki"]


async def test_returns_empty_list_when_no_messages_exist(db_session):
    user = await _create_user(db_session)

    messages = await chat_repositories.find_by_user_id(user.id, db_session)

    assert messages == []


async def test_message_has_correct_user_relationship(db_session):
    user = await _create_user(db_session)
    message = ChatMessage(
        user_id=user.id,
        role="assistant",
        content="Sage cavabi",
    )
    message.user = user
    db_session.add(message)
    await db_session.commit()
    await db_session.refresh(message)

    assert message.user.id == user.id
    assert message.user.telegram_id == user.telegram_id
