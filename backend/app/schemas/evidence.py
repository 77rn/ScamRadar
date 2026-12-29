
from datetime import datetime, timezone
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class Evidence(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    source: str
    category: str
    indicator: str
    value: Optional[str] = None

    severity: Literal["info", "low", "medium", "high"]
    confidence: float = Field(ge=0.0, le=1.0)

    description: str
    source_url: Optional[str] = None

    observed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class SourceResult(BaseModel):
    source: str
    status: Literal["found", "no_match", "unavailable", "skipped"]
    evidence: list[Evidence] = Field(default_factory=list)
    message: Optional[str] = None
