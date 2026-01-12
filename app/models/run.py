from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from typing import Optional
from app.models.base import Base


class Run(Base):
    """Run model - tracks pipeline execution"""
    __tablename__ = "runs"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    status: Mapped[str] = mapped_column(String, default="queued")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow
    )
    finished_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        nullable=True
    )
    
    # Plan parameters
    rounds: Mapped[int] = mapped_column(default=3)
    candidates_per_round: Mapped[int] = mapped_column(default=50)
    max_violations: Mapped[int] = mapped_column(default=1)
    
    # Results
    total_generated: Mapped[int] = mapped_column(default=0)
    total_screened: Mapped[int] = mapped_column(default=0)
    final_count: Mapped[int] = mapped_column(default=0)
