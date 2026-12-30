from typing import Any, Literal

from pydantic import BaseModel, Field


class InvestigationNarrative(BaseModel):
    summary: str = Field(
        description="A short summary of the investigation."
    )

    key_findings: list[str] = Field(
        description="Important findings supported by the supplied evidence."
    )

    recommended_actions: list[str] = Field(
        description="Practical safety actions for the user."
    )

    evidence_caveats: list[str] = Field(
        description="Uncertainties and limitations in the available evidence."
    )


class QuickVerdictMetrics(BaseModel):
    sources_checked: int = 0
    total_sources: int = 0
    evidence_items: int = 0
    strong_indicators: int = 0


class QuickVerdict(BaseModel):
    risk_level: Literal[
        "high_risk",
        "suspicious",
        "insufficient_evidence"
    ]

    display_status: str
    headline: str
    recommended_action: str

    metrics: QuickVerdictMetrics


class SourceFinding(BaseModel):
    source: str
    status: Literal[
        "found",
        "no_match",
        "unavailable",
        "skipped"
    ]

    title: str
    explanation: str
    evidence_count: int = 0


class DetailedReport(BaseModel):
    overall_summary: str
    source_findings: list[SourceFinding] = Field(default_factory=list)
    important_observations: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class TechnicalDetails(BaseModel):
    source_results: list[dict[str, Any]] = Field(default_factory=list)
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    risk_assessment: dict[str, Any] = Field(default_factory=dict)
    ai_report: dict[str, Any] = Field(default_factory=dict)