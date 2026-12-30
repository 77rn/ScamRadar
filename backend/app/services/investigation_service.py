
import asyncio

from app.schemas.evidence import SourceResult
from app.services.urlhaus_service import check_urlhaus
from app.services.dns_service import check_dns
from app.services.urlscan_service import check_urlscan
from app.services.open_web_service import search_open_web


async def collect_evidence(url: str, domain: str) -> list[SourceResult]:
    checks = await asyncio.gather(
        check_urlhaus(url),
        check_dns(domain),
        check_urlscan(domain),
        search_open_web(domain),
        return_exceptions=True,
    )

    results = []

    source_names = [
        "URLhaus",
        "DNS",
        "urlscan.io",
        "Tavily",
    ]

    for source, result in zip(source_names, checks):
        if isinstance(result, Exception):
            results.append(
                SourceResult(
                    source=source,
                    status="unavailable",
                    message="Unexpected error during this source lookup.",
                )
            )
        else:
            results.append(result)

    return results
