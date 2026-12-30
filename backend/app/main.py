
from fastapi import FastAPI

from app.database.database import Base, engine
from sqlalchemy import inspect, text
from app.database import models
from app.api.routes.investigation import router as investigation_router
from fastapi.middleware.cors import CORSMiddleware


# Create database tables.
Base.metadata.create_all(bind=engine)

columns = {
    column["name"]
    for column in inspect(engine).get_columns("investigations")
}

new_columns = {
    "source_results": "JSON",
    "quick_verdict": "JSON",
    "detailed_report": "JSON",
    "technical_details": "JSON",
}

with engine.begin() as connection:
    for column_name, column_type in new_columns.items():
        if column_name not in columns:
            connection.execute(
                text(
                    f"ALTER TABLE investigations "
                    f"ADD COLUMN {column_name} {column_type}"
                )
            )

app = FastAPI(
    title="ScamRadar API",
    description="Evidence-based digital scam investigation platform.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
