from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey
from sqlalchemy.orm import relationship

from ..core.database import Base


class TranslationJob(Base):
    __tablename__ = "translation_jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    source_lang = Column(String(32), nullable=False)
    target_lang = Column(String(32), nullable=False)
    genre = Column(String(64), nullable=False)
    file_path = Column(String(512), nullable=False)
    translated_file_path = Column(String(512), nullable=True)
    status = Column(String(32), nullable=False, default="pending")  # pending|processing|done|failed
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="translations")
