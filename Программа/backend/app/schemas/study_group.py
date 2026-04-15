from typing import List, Optional

from pydantic import BaseModel

from app.schemas.user import UserShort


class DisciplineShort(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}


class StudyGroupCreate(BaseModel):
    name: str
    course: Optional[int] = None
    teacher_id: Optional[int] = None
    discipline_ids: List[int] = []


class StudyGroupUpdate(BaseModel):
    name: Optional[str] = None
    course: Optional[int] = None
    teacher_id: Optional[int] = None
    discipline_ids: Optional[List[int]] = None


class TeacherUpdate(BaseModel):
    teacher_id: Optional[int] = None


class StudyGroupOut(BaseModel):
    id: int
    name: str
    course: Optional[int] = None
    teacher_id: Optional[int] = None
    teacher: Optional[UserShort] = None
    disciplines: List[DisciplineShort] = []

    model_config = {"from_attributes": True}
