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