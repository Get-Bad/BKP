from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class WorkGroup(Base):
    __tablename__ = "work_groups"

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), nullable=False)
    name = Column(String(255), nullable=False)

    assignment = relationship("Assignment", back_populates="work_groups")
    members = relationship("WGMember", back_populates="work_group", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="work_group")


class WGMember(Base):
    __tablename__ = "wg_members"

    id = Column(Integer, primary_key=True, index=True)
    work_group_id = Column(Integer, ForeignKey("work_groups.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    work_group = relationship("WorkGroup", back_populates="members")
    user = relationship("User", back_populates="wg_memberships")
