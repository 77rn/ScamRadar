
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, JSON, String

from app.database.database import Base


class Investigation(Base):
    __tablename__ = "investigations"

    id = Column(Integer, primary_key=True, index=True)

    submitted_url = Column(String, nullable=False)
    normalized_url = Column(String, nullable=False)
    domain = Column(String, nullable=False, index=True)

    status = Column(String, default="completed", nullable=False)

    rdap_status = Column(String, default="pending", nullable=False)
    rdap_data = Column(JSON, nullable=True)

    source_results = Column(JSON, nullable=True)

    # New frontend report fields
    quick_verdict = Column(JSON, nullable=True)
    detailed_report = Column(JSON, nullable=True)
    technical_details = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
