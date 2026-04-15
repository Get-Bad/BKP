from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship

from app.database import Base

# Таблица many-to-many: дисциплина ↔ преподаватели
discipline_teachers = Table(
    "discipline_teachers",
    Base.metadata,
    Column("discipline_id", Integer, ForeignKey("disciplines.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)


class Discipline(Base):
    __tablename__ = "disciplines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)

    teachers = relationship("User", secondary=discipline_teachers, backref="disciplines")
    assignments = relationship("Assignment", back_populates="discipline")
