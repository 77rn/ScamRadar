
from app.schemas.evidence import Evidence, SourceResult
from app.schemas.risk import RiskAssessment
from app.schemas.report import InvestigationNarrative

from app.services.report_formatter import format_investigation_report


def main():

    source_results = [
        SourceResult(
            source="URLhaus",
            status="no_match",
            message="No matching malware URL found.",
        ),
        SourceResult(
            source="DNS",
            status="found",
            message="Domain resolved successfully.",
        ),
        SourceResult(
            source="urlscan.io",
            status="found",
            message="Historical scan found.",
            evidence=[
                Evidence(
                    source="urlscan.io",
                    category="website_scan",
                    indicator="historical_scan_found",
                    severity="info",
                    confidence=0.5,
                    description=(
                        "A historical scan exists. "
                        "No explicit maliciousness score was available."
                    ),
                )
            ],
        ),
        SourceResult(
            source="Tavily",
            status="found",
            message="Open-web results found.",
        ),
    ]

    evidence = [
        Evidence(
            source="urlscan.io",
            category="website_scan",
            indicator="historical_scan_found",
            severity="info",
            confidence=0.5,
            description="A historical scan was recorded.",
        )
    ]

    assessment = RiskAssessment(
        risk_level="insufficient_evidence",
        score=0,
        reasons=[],
        contributing_sources=[],
        limitations=[
            "No strong malicious indicators were identified. "
            "This does not establish that the URL is safe."
        ],
        evidence_count=1,
    )

    ai_report = InvestigationNarrative(
        summary=(
            "The investigation found limited information. "
            "No strong malicious indicators were confirmed."
        ),
        key_findings=[
            "A historical website scan was available."
        ],
        recommended_actions=[
            "Verify the sender before opening the link.",
            "Do not share sensitive information."
        ],
        evidence_caveats=[
            "Some sources may have incomplete information."
        ],
    )

    quick, detailed = format_investigation_report(
        assessment,
        source_results,
        evidence,
        ai_report,
    )

    print("\n========== QUICK VERDICT ==========")
    print(quick.model_dump_json(indent=2))

    print("\n========== DETAILED REPORT ==========")
    print(detailed.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
