# ScamRadar

AI-powered digital scam investigation platform.

ScamRadar investigates suspicious links using domain intelligence,
threat intelligence and AI-assisted evidence analysis.

## Current Progress

### Day 1 - Backend Foundation
- FastAPI application setup
- SQLite database integration
- URL validation and normalization
- RDAP domain registration lookup
- Investigation creation API
- Investigation retrieval API

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- HTTPX
- LangChain
- LangGraph
- Gemini API (planned)

## Running Locally

```bash
cd backend
python -m venv venv


pip install -r requirements.txt


uvicorn app.main:app --reload


