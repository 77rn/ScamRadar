
import dns.asyncresolver
import dns.exception
import dns.resolver

from app.schemas.evidence import Evidence, SourceResult


async def check_dns(domain: str) -> SourceResult:
    resolver = dns.asyncresolver.Resolver()
    resolver.lifetime = 5

    record_types = ["A", "AAAA", "MX", "NS", "TXT"]
    evidence = []
    errors = []

    for record_type in record_types:
        try:
            answers = await resolver.resolve(
                domain,
                record_type,
                lifetime=5
            )

            values = [str(record) for record in answers]

            if values:
                evidence.append(
                    Evidence(
                        source="DNS",
                        category="domain_infrastructure",
                        indicator=f"dns_{record_type.lower()}_records",
                        value=", ".join(values[:10]),
                        severity="info",
                        confidence=0.90,
                        description=(
                            f"Domain has {record_type} DNS records."
                        )
                    )
                )

        except dns.resolver.NXDOMAIN:
            return SourceResult(
                source="DNS",
                status="no_match",
                message="The domain does not exist in DNS."
            )

        except dns.resolver.NoAnswer:
            continue

        except (dns.exception.DNSException, OSError):
            errors.append(record_type)

    if evidence:
        return SourceResult(
            source="DNS",
            status="found",
            evidence=evidence,
            message="DNS records were retrieved."
        )

    if errors:
        return SourceResult(
            source="DNS",
            status="unavailable",
            message="DNS lookup could not be completed."
        )

    return SourceResult(
        source="DNS",
        status="no_match",
        message="No supported DNS records were found."
    )
