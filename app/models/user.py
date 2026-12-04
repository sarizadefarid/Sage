from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, Identity, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.chat_message import ChatMessage


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger,Identity(always=True), primary_key=True)

    telegram_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    username: Mapped[str | None] = mapped_column(String(100), nullable=True)

    first_name: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage",
        back_populates="user"
    )

    __table_args__ = (UniqueConstraint("telegram_id", name="uq_users_telegram_id"),)
