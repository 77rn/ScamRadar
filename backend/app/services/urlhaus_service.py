
import httpx

from app.config import settings
from app.schemas.evidence import Evidence, SourceResult


URLHAUS_API = "https://urlhaus-api.abuse.ch/v1/url/"


async def check_urlhaus(url: str) -> SourceResult:
    if not settings.URLHAUS_AUTH_KEY:
        return SourceResult(
            source="URLhaus",
            status="skipped",
            message="URLhaus API key is not configured."
        )

    headers = {
        "Auth-Key": settings.URLHAUS_AUTH_KEY
    }

    try:
        async with httpx.AsyncClient(
            timeout=settings.REQUEST_TIMEOUT
        ) as client:
            response = await client.post(
                URLHAUS_API,
                data={"url": url},
                headers=headers
            )
            response.raise_for_status()
            data = response.json()

        query_status = data.get("query_status")

        if query_status == "no_results":
            return SourceResult(
                source="URLhaus",
                status="no_match",
                message="URL was not found in the URLhaus database."
            )

        if query_status != "ok":
            return SourceResult(
                source="URLhaus",
                status="unavailable",
                message=f"Unexpected URLhaus response: {query_status}"
            )

        evidence = Evidence(
            source="URLhaus",
            category="threat_intelligence",
            indicator="malware_url_match",
            value=data.get("url_status", "listed"),
            severity="high",
            confidence=0.95,
            description=(
                "This URL is listed in URLhaus as a malware-related URL."
            ),
            source_url=data.get("urlhaus_reference")
        )

        return SourceResult(
            source="URLhaus",
            status="found",
            evidence=[evidence],
            message="A matching URL was found."
        )

    except (httpx.HTTPError, ValueError) as exc:
        return SourceResult(
            source="URLhaus",
            status="unavailable",
            message=f"URLhaus lookup failed: {type(exc).__name__}"
        )
