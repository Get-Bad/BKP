from typing import List, Optional

from pydantic import BaseModel

from app.schemas.user import UserShort


class DisciplineCreate(BaseModel):
    name: str
    teacher_ids: List[int] = []


class DisciplineUpdate(BaseModel):
    name: Optional[str] = None
    teacher_ids: Optional[List[int]] = None


class DisciplineOut(BaseModel):
    id: int
    name: str
    teachers: List[UserShort] = []

    model_config = {"from_attributes": True}
