
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Investigation

from app.schemas.investigation import (
    InvestigationRequest,
    InvestigationResponse,
)

from app.services.url_service import (
    normalize_url,
    URLValidationError,
)

from app.services.rdap_service import lookup_domain

from app.agents.investigation_graph import investigation_graph

from app.services.report_formatter import (
    format_investigation_report,
)


router = APIRouter(
    prefix="/investigations",
    tags=["Investigations"],
)


@router.post("/", response_model=InvestigationResponse, status_code=201)
async def create_investigation(
    payload: InvestigationRequest,
    db: Session = Depends(get_db),
):
    try:
        # 1. Normalize and validate the submitted URL.
        normalized_url, domain = normalize_url(payload.url)

        # 2. Perform the existing RDAP lookup.
        rdap_result = lookup_domain(domain)

        # 3. Run the complete LangGraph investigation.
        graph_result = await investigation_graph.ainvoke({
            "url": normalized_url,
        })

        source_results = graph_result["source_results"]
        evidence = graph_result["evidence"]
        assessment = graph_result["assessment"]
        ai_report = graph_result["report"]

        # 4. Generate frontend-friendly reports.
        quick_verdict, detailed_report = format_investigation_report(
            assessment=assessment,
            source_results=source_results,
            evidence=evidence,
            ai_report=ai_report,
        )

        # 5. Preserve the original technical investigation data.
        technical_details = {
            "source_results": [
                item.model_dump(mode="json")
                for item in source_results
            ],
            "evidence": [
                item.model_dump(mode="json")
                for item in evidence
            ],
            "risk_assessment": assessment.model_dump(mode="json"),
            "ai_report": ai_report.model_dump(mode="json"),
        }

        # 6. Save the complete investigation in SQLite.
        investigation = Investigation(
            submitted_url=payload.url,
            normalized_url=normalized_url,
            domain=domain,
            status="completed",
            rdap_status=rdap_result.get("status", "unavailable"),
            rdap_data=rdap_result,

            source_results=technical_details["source_results"],
            quick_verdict=quick_verdict.model_dump(mode="json"),
            detailed_report=detailed_report.model_dump(mode="json"),
            technical_details=technical_details,
        )

        db.add(investigation)
        db.commit()
        db.refresh(investigation)

        return investigation

    except URLValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )

    except Exception as exc:
        db.rollback()

        print(
            f"[API] Investigation failed: {type(exc).__name__}: {exc}",
            flush=True,
        )

        raise HTTPException(
            status_code=500,
            detail="The investigation could not be completed. Please try again.",
        )


@router.get(
    "/{investigation_id}",
    response_model=InvestigationResponse,
)
def get_investigation(
    investigation_id: int,
    db: Session = Depends(get_db),
):
    investigation = (
        db.query(Investigation)
        .filter(Investigation.id == investigation_id)
        .first()
    )

    if not investigation:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found.",
        )

    return investigation



@router.get("/{investigation_id}/technical")
def get_investigation_technical_details(
    investigation_id: int,
    db: Session = Depends(get_db),
):
    investigation = (
        db.query(Investigation)
        .filter(Investigation.id == investigation_id)
        .first()
    )

    if not investigation:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found.",
        )

    return {
        "rdap_status": investigation.rdap_status,
        "rdap_data": investigation.rdap_data,
        "technical_details": investigation.technical_details,
    }
