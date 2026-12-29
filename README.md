# ScamRadar

**AI-powered digital scam investigation platform**

ScamRadar helps users investigate suspicious links received through WhatsApp, SMS, emails, social media, and other online sources. It collects evidence from multiple security intelligence services and will use AI to explain potential risks.

## Tech Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

### Investigation & Intelligence
- RDAP – Domain registration information
- URLhaus – Malware URL threat intelligence
- DNS – Domain infrastructure analysis
- urlscan.io – Historical website scan results
- HTTPX – Asynchronous HTTP requests
- dnspython – DNS record lookups

### AI (Upcoming)
- Google Gemini
- LangChain
- LangGraph

### Frontend (Upcoming)
- React
- Vite
- Tailwind CSS

## Current Progress

### Day 1 – Backend Foundation
- Set up FastAPI backend.
- Configured SQLite database with SQLAlchemy.
- Implemented URL validation and normalization.
- Integrated RDAP for domain registration lookup.
- Created investigation API endpoints.
- Implemented investigation storage and retrieval.

### Day 2 – Multi-source Evidence Collection
- Created a standardized Evidence and SourceResult schema.
- Integrated URLhaus for known malware URL lookups.
- Implemented DNS record collection (A, AAAA, MX, NS, TXT).
- Integrated urlscan.io historical scan search.
- Implemented concurrent investigation using asyncio.
- Combined results from multiple intelligence sources.
- Stored investigation source results in SQLite.
- Added environment-based API configuration.

## Project Structure

```text
ScamRadar/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── database/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── config.py
│   │   └── main.py
│   ├── requirements.txt
│   └── .env
├── .gitignore
└── README.md