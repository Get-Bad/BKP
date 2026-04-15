from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AttachmentOut(BaseModel):
    id: int
    assignment_id: int
    filename: str
    original_name: str
    file_size: int
    content_type: str
    uploaded_by: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}
