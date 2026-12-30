
import httpx

from app.config import settings
from app.schemas.evidence import Evidence, SourceResult
import re


TAVILY_SEARCH_URL = "https://api.tavily.com/search"


async def search_open_web(domain: str) -> SourceResult:
    if not settings.TAVILY_API_KEY:
        return SourceResult(
            source="tavily",
            status="skipped",
            message="Tavily API key is not configured."
        )

    # Search using the domain only, not the complete submitted URL.
    query = (
        f'"{domain}" scam OR fraud OR phishing '
        f'OR complaints OR reviews'
    )

    payload = {
        "query": query,
        "search_depth": "basic",
        "max_results": 5,
        "include_answer": False,
        "include_raw_content": False,
    }

    headers = {
        "Authorization": f"Bearer {settings.TAVILY_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                TAVILY_SEARCH_URL,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()

        evidence_items = []

        for result in data.get("results", []):
            title = result.get("title", "")
            url = result.get("url", "")
            content = result.get("content", "")
            score = result.get("score", 0.0)

            # Keep only results that explicitly mention this domain.
            combined_text = f"{title} {content} {url}".lower()

            domain_pattern = (
            rf"(?<![a-z0-9.-]){re.escape(domain.lower())}"
            rf"(?![a-z0-9.-])"
        )

            if not re.search(domain_pattern, combined_text):
                continue

            evidence_items.append(
                Evidence(
                    source="tavily",
                    category="open_web_intelligence",
                    indicator="web_mention",
                    value=domain,
                    severity="info",
                    confidence=0.5,
                    description=(
                        f"Search result: {title}\n"
                        f"Content: {content[:1000]}\n"
                        f"Search relevance score: {score}"
                    ),
                    source_url=url,
                )
            )

        return SourceResult(
            source="tavily",
            status="found" if evidence_items else "no_match",
            evidence=evidence_items,
            message=(
                f"Found {len(evidence_items)} relevant web results."
                if evidence_items
                else "No matching web results were found."
            ),
        )

    except httpx.TimeoutException:
        return SourceResult(
            source="tavily",
            status="unavailable",
            message="Tavily search timed out."
        )

    except httpx.HTTPStatusError as exc:
        return SourceResult(
            source="tavily",
            status="unavailable",
            message=f"Tavily returned HTTP {exc.response.status_code}."
        )

    except Exception:
        return SourceResult(
            source="tavily",
            status="unavailable",
            message="Open web intelligence search failed."
        )
