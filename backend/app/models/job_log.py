from sqlalchemy import Column, Integer, String, DateTime, UUID, ForeignKey, Index, func
from app.models.base import Base


class JobLog(Base):
    __tablename__ = "job_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(
        UUID(as_uuid=True), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False
    )
    level = Column(String(10), default="info", nullable=False)
    message = Column(String, nullable=False)
    logged_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    __table_args__ = (Index("idx_job_logs_job_id", "job_id"),)
