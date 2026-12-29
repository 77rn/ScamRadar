
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Investigation
from app.schemas.investigation import (
    InvestigationRequest,
    InvestigationResponse
)
from app.services.url_service import (
    normalize_url,
    URLValidationError
)
from app.services.rdap_service import lookup_domain
from app.services.investigation_service import collect_evidence


router = APIRouter(
    prefix="/investigations",
    tags=["Investigations"]
)



@router.post("/", response_model=InvestigationResponse, status_code=201)
async def create_investigation(
    payload: InvestigationRequest,
    db: Session = Depends(get_db)
):
    normalized_url, domain = normalize_url(payload.url)

    # Existing RDAP lookup
    rdap_result = lookup_domain(domain)

    # New multi-source investigation
    source_results = await collect_evidence(
        normalized_url,
        domain
    )

    investigation = Investigation(
        submitted_url=payload.url,
        normalized_url=normalized_url,
        domain=domain,
        status="completed",
        rdap_status=rdap_result.get("status", "unavailable"),
        rdap_data=rdap_result,
        source_results=[
            result.model_dump(mode="json")
            for result in source_results
        ]
    )

    db.add(investigation)
    db.commit()
    db.refresh(investigation)

    return investigation



@router.get(
    "/{investigation_id}",
    response_model=InvestigationResponse
)
def get_investigation(
    investigation_id: int,
    db: Session = Depends(get_db)
):
    investigation = db.query(Investigation).filter(
        Investigation.id == investigation_id
    ).first()

    if not investigation:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found."
        )

    return investigation
