from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.schemas.user import UserShort


class MessageOut(BaseModel):
    id: int
    sender_id: int
    receiver_id: Optional[int] = None
    work_group_id: Optional[int] = None
    content: str
    created_at: datetime
    sender: Optional[UserShort] = None

    model_config = {"from_attributes": True}
