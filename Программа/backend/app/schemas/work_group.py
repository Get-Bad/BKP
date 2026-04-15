from typing import List, Optional

from pydantic import BaseModel

from app.schemas.user import UserShort


class WorkGroupCreate(BaseModel):
    name: str


class WorkGroupUpdate(BaseModel):
    name: Optional[str] = None


class MemberAdd(BaseModel):
    user_id: int


class WGMemberOut(BaseModel):
    id: int
    user_id: int
    work_group_id: int
    user: Optional[UserShort] = None

    model_config = {"from_attributes": True}


class WorkGroupOut(BaseModel):
    id: int
    assignment_id: int
    name: str
    members: List[WGMemberOut] = []

    model_config = {"from_attributes": True}
