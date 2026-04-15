from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from app.database import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)       # имя файла на диске (uuid)
    original_name = Column(String(255), nullable=False)  # оригинальное имя файла
    file_size = Column(Integer, nullable=False)          # размер в байтах
    content_type = Column(String(100), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    assignment = relationship("Assignment", back_populates="attachments")
    uploader = relationship("User")
