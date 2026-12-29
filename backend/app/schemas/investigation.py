
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class InvestigationRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


class InvestigationResponse(BaseModel):
    id: int
    submitted_url: str
    normalized_url: str
    domain: str
    status: str
    rdap_status: str
    rdap_data: Optional[dict[str, Any]] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
    source_results: Optional[list[dict]] = None
