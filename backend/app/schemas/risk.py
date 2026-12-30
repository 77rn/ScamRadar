from typing import Literal

from pydantic import BaseModel, Field


class RiskAssessment(BaseModel):
    risk_level: Literal[
        "high_risk",
        "suspicious",
        "insufficient_evidence",
    ]

    score: int = Field(ge=0, le=100)

    reasons: list[str] = Field(default_factory=list)
    contributing_sources: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)

    evidence_count: int = 0