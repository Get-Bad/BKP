import enum
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class AssignmentStatus(str, enum.Enum):
    not_started = "not_started"
    in_progress = "in_progress"
    on_review = "on_review"
    completed = "completed"


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    deadline = Column(DateTime, nullable=True)
    status = Column(Enum(AssignmentStatus), nullable=False, default=AssignmentStatus.not_started)
    is_group = Column(Boolean, default=False)
    group_id = Column(Integer, ForeignKey("study_groups.id"), nullable=True)
    discipline_id = Column(Integer, ForeignKey("disciplines.id"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    creator = relationship("User", back_populates="created_assignments")
    discipline = relationship("Discipline", back_populates="assignments")
    study_group = relationship("StudyGroup")
    work_groups = relationship("WorkGroup", back_populates="assignment", cascade="all, delete-orphan")
    grades = relationship("Grade", back_populates="assignment", cascade="all, delete-orphan")
    attachments = relationship("Attachment", back_populates="assignment", cascade="all, delete-orphan")
