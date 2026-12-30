
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.report import (
    QuickVerdict,
    DetailedReport,
)


class InvestigationRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


class InvestigationResponse(BaseModel):
    id: int
    submitted_url: str
    normalized_url: str
    domain: str
    status: str
    created_at: datetime

    quick_verdict: QuickVerdict
    detailed_report: DetailedReport

    model_config = ConfigDict(from_attributes=True)
