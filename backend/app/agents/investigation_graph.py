from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.schemas.evidence import Evidence, SourceResult
from app.schemas.risk import RiskAssessment
from app.schemas.report import InvestigationNarrative

from app.services.investigation_service import collect_evidence
from app.services.evidence_service import correlate_evidence
from app.services.risk_service import assess_risk
from app.services.report_service import generate_report
from app.services.url_service import normalize_url

from typing import TypedDict, NotRequired


class InvestigationState(TypedDict):
    url: str
    domain: NotRequired[str]

    source_results: NotRequired[list[SourceResult]]
    evidence: NotRequired[list[Evidence]]
    assessment: NotRequired[RiskAssessment]
    report: NotRequired[InvestigationNarrative]


def normalize_node(state: InvestigationState):
    normalized_url, domain = normalize_url(state["url"])

    print(f"[GRAPH] Normalized URL: {normalized_url}")
    print(f"[GRAPH] Extracted domain: {domain}")

    return {
        "url": normalized_url,
        "domain": domain,
    }

# Node 1: Collect intelligence from all sources.
async def collect_node(state: InvestigationState):
    print("[GRAPH] Starting intelligence collection...", flush=True)
    results = await collect_evidence(
        state["url"],
        state["domain"],
    )

    print("[GRAPH] Intelligence collection completed.", flush=True)

    for result in results:
        print(
            f"[SOURCE] {result.source}: {result.status}",
            flush=True,
        )

    return {
        "source_results": results
    }


# Node 2: Correlate and remove duplicate evidence.
def correlate_node(state: InvestigationState):
    print("[GRAPH] Correlating evidence...", flush=True)

    evidence = correlate_evidence(state["source_results"])

    print(f"[GRAPH] Evidence count: {len(evidence)}", flush=True)

    return {
        "evidence": evidence
    }


# Node 3: Calculate deterministic risk.
def risk_node(state: InvestigationState):
    print("[GRAPH] Calculating risk...", flush=True)

    assessment = assess_risk(
        evidence=state["evidence"],
        source_results=state["source_results"],
    )

    print(
        f"[GRAPH] Risk assessment: {assessment.risk_level}",
        flush=True,
    )

    return {
        "assessment": assessment
    }


# Node 4: Generate AI explanation.
async def report_node(state: InvestigationState):
    print("[GRAPH] Starting Gemini report generation...", flush=True)

    report = await generate_report(
        url=state["url"],
        domain=state["domain"],
        source_results=state["source_results"],
        evidence=state["evidence"],
        assessment=state["assessment"],
    )

    print("[GRAPH] Gemini report completed.", flush=True)

    return {
        "report": report
    }


# Construct the graph.
builder = StateGraph(InvestigationState)

builder.add_node("collect", collect_node)
builder.add_node("correlate", correlate_node)
builder.add_node("assess_risk", risk_node)
builder.add_node("generate_report", report_node)

builder.add_node("normalize", normalize_node)

builder.add_edge(START, "normalize")
builder.add_edge("normalize", "collect")
builder.add_edge("collect", "correlate")
builder.add_edge("correlate", "assess_risk")
builder.add_edge("assess_risk", "generate_report")
builder.add_edge("generate_report", END)

investigation_graph = builder.compile()