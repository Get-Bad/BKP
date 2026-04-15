import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class UserRole(str, enum.Enum):
    admin = "admin"
    teacher = "teacher"
    student = "student"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.student)
    created_at = Column(DateTime, default=datetime.utcnow)

    taught_groups = relationship("StudyGroup", back_populates="teacher", foreign_keys="StudyGroup.teacher_id")
    # disciplines — через backref="disciplines" из Discipline.teachers (many-to-many)
    created_assignments = relationship("Assignment", back_populates="creator")
    grades = relationship("Grade", back_populates="student", foreign_keys="Grade.student_id")
    wg_memberships = relationship("WGMember", back_populates="user")
    sent_messages = relationship("Message", back_populates="sender", foreign_keys="Message.sender_id")
    received_messages = relationship("Message", back_populates="receiver", foreign_keys="Message.receiver_id")
