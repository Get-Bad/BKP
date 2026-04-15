from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship

from app.database import Base

group_members = Table(
    "group_members",
    Base.metadata,
    Column("group_id", Integer, ForeignKey("study_groups.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)

# Таблица many-to-many: группа ↔ дисциплины
group_disciplines = Table(
    "group_disciplines",
    Base.metadata,
    Column("group_id", Integer, ForeignKey("study_groups.id", ondelete="CASCADE"), primary_key=True),
    Column("discipline_id", Integer, ForeignKey("disciplines.id", ondelete="CASCADE"), primary_key=True),
)


class StudyGroup(Base):
    __tablename__ = "study_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    course = Column(Integer, nullable=True)  # 1–6
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    teacher = relationship("User", back_populates="taught_groups", foreign_keys=[teacher_id])
    disciplines = relationship("Discipline", secondary=group_disciplines, backref="groups")
    students = relationship("User", secondary=group_members, viewonly=True)
