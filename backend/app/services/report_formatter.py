
from app.schemas.evidence import Evidence, SourceResult
from app.schemas.risk import RiskAssessment
from app.schemas.report import (
    InvestigationNarrative,
    QuickVerdict,
    QuickVerdictMetrics,
    DetailedReport,
    SourceFinding,
)


def build_quick_verdict(
    assessment: RiskAssessment,
    source_results: list[SourceResult],
    evidence: list[Evidence],
) -> QuickVerdict:

    risk_messages = {
        "high_risk": {
            "status": "High risk",
            "headline": (
                "We found strong warning signs associated "
                "with this link."
            ),
            "action": (
                "Do not open this link or enter personal, "
                "login, or payment information."
            ),
        },
        "suspicious": {
            "status": "Suspicious",
            "headline": (
                "We found warning signs that deserve "
                "further attention."
            ),
            "action": (
                "Avoid interacting with this link until "
                "you independently verify its destination."
            ),
        },
        "insufficient_evidence": {
            "status": "Not enough information",
            "headline": (
                "We couldn't confirm whether this link "
                "is safe."
            ),
            "action": (
                "Verify who sent you this link and avoid "
                "sharing sensitive information."
            ),
        },
    }

    messages = risk_messages[assessment.risk_level]

    # Only successfully queried sources count as checked.
    sources_checked = sum(
        1 for result in source_results
        if result.status in {"found", "no_match"}
    )

    # Count findings that contributed to the risk assessment.
    contributing = {
        source.lower() for source in assessment.contributing_sources
    }

    strong_indicators = sum(
        1 for item in evidence
        if item.source.lower() in contributing
        and item.severity == "high"
    )

    return QuickVerdict(
        risk_level=assessment.risk_level,
        display_status=messages["status"],
        headline=messages["headline"],
        recommended_action=messages["action"],
        metrics=QuickVerdictMetrics(
            sources_checked=sources_checked,
            total_sources=len(source_results),
            evidence_items=len(evidence),
            strong_indicators=strong_indicators,
        ),
    )



def build_source_findings(
    source_results: list[SourceResult],
) -> list[SourceFinding]:

    findings = []

    for result in source_results:
        source = result.source.lower()
        count = len(result.evidence)

        title = "Information available"
        explanation = ""

        if result.status == "no_match":
            title = "No threat match found"
            explanation = (
                "No matching threat record was found in this source. "
                "This alone does not establish safety."
            )

        elif result.status == "unavailable":
            title = "Check unavailable"
            explanation = (
                result.message or "This source could not be checked."
            )

        elif result.status == "skipped":
            title = "Check skipped"
            explanation = (
                result.message or "This source was not checked."
            )

        elif source == "dns":
            title = "Domain records found"

            record_types = sorted({
                item.indicator.removeprefix("dns_").upper()
                for item in result.evidence
                if item.indicator.startswith("dns_")
            })

            explanation = (
                f"Found {len(record_types)} types of DNS records"
                + (f": {', '.join(record_types)}." if record_types else ".")
                + " These describe domain infrastructure, not website safety."
            )

        elif source in {"urlscan", "urlscan.io"}:
            historical_count = sum(
                item.indicator == "historical_scan_found"
                for item in result.evidence
            )

            positive_count = sum(
                item.indicator == "positive_maliciousness_score"
                for item in result.evidence
            )

            if positive_count:
                title = "Positive scan findings"
                explanation = (
                    f"{positive_count} scan finding(s) reported a "
                    "positive maliciousness score. Review the scan "
                    "details before drawing conclusions."
                )
            elif historical_count:
                title = "Historical scans found"
                explanation = (
                    f"{historical_count} historical scan(s) were found, "
                    "but they contained no explicit maliciousness score. "
                    "A historical scan alone is not a threat detection."
                )
            else:
                explanation = "The source returned scan information."

        elif source in {"tavily", "open_web"}:
            title = "Third-party web references found"
            explanation = (
                f"{count} relevant web reference(s) were found. "
                "These may contain reputation claims or user reports, "
                "but they are not independently verified threat detections."
            )

        else:
            descriptions = list(dict.fromkeys(
                item.description
                for item in result.evidence
                if item.description
            ))

            explanation = " ".join(descriptions[:2]) or (
                result.message or "The source returned information."
            )

        findings.append(
            SourceFinding(
                source=result.source,
                status=result.status,
                title=title,
                explanation=explanation,
                evidence_count=count,
            )
        )

    return findings


def build_detailed_report(
    assessment: RiskAssessment,
    source_results: list[SourceResult],
    ai_report: InvestigationNarrative,
) -> DetailedReport:

    observations = list(dict.fromkeys(assessment.reasons))

    if not observations:
        observations = [
            "No strong malicious indicators were confirmed by the available checks.",
            "DNS records and historical scans provide technical context, "
            "but do not independently establish website safety."
    ]

    limitations = list(dict.fromkeys(assessment.limitations))

    if not limitations:
        limitations = [
            "Available checks did not confirm malicious activity. "
            "This does not guarantee that the link is safe."
        ]

    return DetailedReport(
        overall_summary=ai_report.summary,
        source_findings=build_source_findings(source_results),
        important_observations=observations,
        recommended_actions=ai_report.recommended_actions,
        limitations=limitations,
    )


def format_investigation_report(
    assessment: RiskAssessment,
    source_results: list[SourceResult],
    evidence: list[Evidence],
    ai_report: InvestigationNarrative,
):

    quick_verdict = build_quick_verdict(
        assessment,
        source_results,
        evidence,
    )

    detailed_report = build_detailed_report(
        assessment,
        source_results,
        ai_report,
    )

    return quick_verdict, detailed_report
