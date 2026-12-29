
from fastapi import FastAPI

from app.database.database import Base, engine
from app.database import models
from app.api.routes.investigation import router as investigation_router


# Create database tables.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ScamRadar API",
    description="Evidence-based digital scam investigation platform.",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to ScamRadar API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


app.include_router(
    investigation_router,
    prefix="/api/v1"
)
