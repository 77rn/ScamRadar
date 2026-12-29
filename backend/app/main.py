
from fastapi import FastAPI

from app.database.database import Base, engine
from sqlalchemy import inspect, text
from app.database import models
from app.api.routes.investigation import router as investigation_router


# Create database tables.
Base.metadata.create_all(bind=engine)

columns = {
    column["name"]
    for column in inspect(engine).get_columns("investigations")
}

if "source_results" not in columns:
    with engine.begin() as connection:
        connection.execute(
            text("ALTER TABLE investigations ADD COLUMN source_results JSON")
        )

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
