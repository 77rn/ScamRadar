
from app.schemas.evidence import Evidence
from app.services.risk_service import assess_risk


def make_evidence(indicator, severity, source="urlscan.io"):
    return Evidence(
        source=source,
        category="website_scan",
        indicator=indicator,
        value="Test value",
        severity=severity,
        confidence=0.9,
        description="Test evidence"
    )


def test_historical_scan():
    evidence = [
        make_evidence("historical_scan_found", "info")
    ]

    result = assess_risk(evidence, [])

    assert result.score == 0
    assert result.risk_level == "insufficient_evidence"


def test_positive_urlscan_score():
    evidence = [
        make_evidence("positive_maliciousness_score", "medium")
    ]

    result = assess_risk(evidence, [])

    assert result.score == 40
    assert result.risk_level == "suspicious"


def test_high_urlscan_score():
    evidence = [
        make_evidence("positive_maliciousness_score", "high")
    ]

    result = assess_risk(evidence, [])

    assert result.score == 70
    assert result.risk_level == "high_risk"


if __name__ == "__main__":
    test_historical_scan()
    test_positive_urlscan_score()
    test_high_urlscan_score()

    print("All risk-engine tests passed!")
