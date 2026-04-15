from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.assignment import AssignmentStatus


class AssignmentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    is_group: bool = False
    group_id: Optional[int] = None
    discipline_id: Optional[int] = None


class AssignmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    is_group: Optional[bool] = None
    group_id: Optional[int] = None
    discipline_id: Optional[int] = None


class AssignmentStatusUpdate(BaseModel):
    status: AssignmentStatus


class AssignmentOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    status: AssignmentStatus
    is_group: bool
    group_id: Optional[int] = None
    discipline_id: Optional[int] = None
    created_by: Optional[int] = None

    model_config = {"from_attributes": True}
