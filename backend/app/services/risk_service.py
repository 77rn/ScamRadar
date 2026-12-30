
from app.schemas.evidence import Evidence, SourceResult
from app.schemas.risk import RiskAssessment


URLSCAN_SOURCES = {"urlscan", "urlscan.io"}


def assess_risk(
    evidence: list[Evidence],
    source_results: list[SourceResult],
) -> RiskAssessment:

    score = 0
    reasons = []
    contributing_sources = set()

    # 1. URLhaus: strong malware indicator.
    urlhaus_matches = [
        item for item in evidence
        if item.source.lower() == "urlhaus"
        and item.indicator == "malware_url_match"
    ]

    if urlhaus_matches:
        score = max(score, 90)
        reasons.append("URLhaus reported a malware URL match.")
        contributing_sources.add("urlhaus")

    # 2. urlscan: historical scans alone do not contribute risk.
    urlscan_items = [
        item for item in evidence
        if item.source.lower() in URLSCAN_SOURCES
        and item.indicator == "positive_maliciousness_score"
    ]

    for item in urlscan_items:

        if item.severity == "high":
            score = max(score, 70)
            reasons.append(
                "urlscan reported a high-severity maliciousness score."
            )
            contributing_sources.add("urlscan.io")

        elif item.severity == "medium":
            score = max(score, 40)
            reasons.append(
                "urlscan reported a positive maliciousness score."
            )
            contributing_sources.add("urlscan.io")

        elif item.severity == "low":
            score = max(score, 15)
            reasons.append(
                "urlscan reported a low-severity finding."
            )
            contributing_sources.add("urlscan.io")

    # 3. Other technical sources.
    for item in evidence:

        source = item.source.lower()

        if source in {"urlhaus", "tavily"} | URLSCAN_SOURCES:
            continue

        if item.severity == "high":
            score = max(score, 60)
            reasons.append(
                f"{item.source} reported a high-severity finding."
            )
            contributing_sources.add(item.source)

        elif item.severity == "medium":
            score = max(score, 30)
            reasons.append(
                f"{item.source} reported a medium-severity finding."
            )
            contributing_sources.add(item.source)

    # 4. Corroboration bonus.
    if len(contributing_sources) >= 2:
        score = min(score + 10, 100)

    # 5. Final classification.
    if score >= 70:
        risk_level = "high_risk"
    elif score >= 25:
        risk_level = "suspicious"
    else:
        risk_level = "insufficient_evidence"

    # 6. Investigation limitations.
    limitations = []

    unavailable_sources = [
        result.source
        for result in source_results
        if result.status in {"unavailable", "skipped"}
    ]

    if unavailable_sources:
        limitations.append(
            "Some intelligence sources were unavailable or skipped: "
            + ", ".join(unavailable_sources)
        )

    if score == 0:
        limitations.append(
            "No strong malicious indicators were identified. "
            "This does not establish that the URL is safe."
        )

    return RiskAssessment(
        risk_level=risk_level,
        score=score,
        reasons=list(dict.fromkeys(reasons)),
        contributing_sources=sorted(contributing_sources),
        limitations=limitations,
        evidence_count=len(evidence),
    )
