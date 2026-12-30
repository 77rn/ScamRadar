from app.schemas.evidence import Evidence, SourceResult


def correlate_evidence(
    source_results: list[SourceResult],
) -> list[Evidence]:

    correlated = []
    seen = set()

    for result in source_results:
        for evidence in result.evidence:

            # Identify duplicate findings from the same source.
            key = (
                evidence.source,
                evidence.indicator,
                evidence.value,
                evidence.source_url,
            )

            if key in seen:
                continue

            seen.add(key)
            correlated.append(evidence)

    return correlated