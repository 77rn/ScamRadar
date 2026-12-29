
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


router = APIRouter(
    prefix="/investigations",
    tags=["Investigations"]
)


@router.post(
    "/",
    response_model=InvestigationResponse,
    status_code=201
)
def create_investigation(
    request: InvestigationRequest,
    db: Session = Depends(get_db)
):
    try:
        normalized_url, domain = normalize_url(request.url)
    except URLValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    # Retrieve domain registration information.
    rdap_result = lookup_domain(domain)

    investigation = Investigation(
        submitted_url=request.url,
        normalized_url=normalized_url,
        domain=domain,
        status="completed",
        rdap_status=rdap_result["status"],
        rdap_data=rdap_result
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
