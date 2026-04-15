from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from app.schemas.user import UserShort


class GradeCreate(BaseModel):
    student_id: int
    grade: int
    comment: Optional[str] = None

    @field_validator("grade")
    @classmethod
    def grade_range(cls, v: int) -> int:
        if not 1 <= v <= 5:
            raise ValueError("Оценка должна быть от 1 до 5")
        return v


class GradeUpdate(BaseModel):
    grade: Optional[int] = None
    comment: Optional[str] = None

    @field_validator("grade")
    @classmethod
    def grade_range(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and not 1 <= v <= 5:
            raise ValueError("Оценка должна быть от 1 до 5")
        return v


class GradeOut(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    grade: int
    comment: Optional[str] = None
    created_at: datetime
    student: Optional[UserShort] = None

    model_config = {"from_attributes": True}
