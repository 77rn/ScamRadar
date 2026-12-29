
import httpx

from app.config import settings
from app.schemas.evidence import Evidence, SourceResult


URLSCAN_SEARCH_API = "https://urlscan.io/api/v1/search/"


async def check_urlscan(domain: str) -> SourceResult:
    headers = {}

    if settings.URLSCAN_API_KEY:
        headers["api-key"] = settings.URLSCAN_API_KEY

    headers = {"api-key": settings.URLSCAN_API_KEY}
    params = {"q": f"domain:{domain}", "size": 5}

    try:
        async with httpx.AsyncClient(
            timeout=settings.REQUEST_TIMEOUT
        ) as client:
            response = await client.get(
                URLSCAN_SEARCH_API,
                params=params,
                headers=headers
            )
            response.raise_for_status()
            data = response.json()

        results = data.get("results", [])

        if not results:
            return SourceResult(
                source="urlscan.io",
                status="no_match",
                message="No historical scans were found for this domain."
            )

        evidence = []

        for result in results:
            verdicts = result.get("verdicts", {})
            urlscan_verdict = verdicts.get("urlscan", {})

            score = urlscan_verdict.get("score")
            categories = urlscan_verdict.get("categories", [])

            has_positive_score = (
                isinstance(score, (int, float)) and score > 0
            )

            task = result.get("task", {})
            page = result.get("page", {})
            scan_id = task.get("uuid")

            evidence.append(
                Evidence(
                    source="urlscan.io",
                    category="website_scan",
                    indicator=(
                        "positive_maliciousness_score"
                        if has_positive_score
                        else "historical_scan_found"
                    ),
                    value=(
                        f"Score: {score}; Categories: {categories}"
                    ),
                    severity=(
                        "high" if isinstance(score, (int, float))
                        and score >= 50
                        else "medium" if has_positive_score
                        else "info"
                    ),
                    confidence=(
                        0.90 if isinstance(score, (int, float))
                        and score >= 50
                        else 0.70 if has_positive_score
                        else 0.50
                    ),
                    description=(
                        "urlscan recorded a positive maliciousness score."
                        if has_positive_score
                        else "A historical scan exists. This alone "
                             "does not establish malicious activity."
                    ),
                    source_url=(
                        f"https://urlscan.io/result/{scan_id}/"
                        if scan_id else None
                    )
                )
            )

        return SourceResult(
            source="urlscan.io",
            status="found",
            evidence=evidence,
            message=f"Found {len(results)} historical scan(s)."
        )

    except (httpx.HTTPError, ValueError) as exc:
        return SourceResult(
            source="urlscan.io",
            status="unavailable",
            message=f"urlscan.io lookup failed: {type(exc).__name__}"
        )
