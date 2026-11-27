from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ChatMessage(BaseModel):
    message: str
    user_id: int


class ChatMessageResponse(BaseModel):
    id: int
    user_id: int
    role: str
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)