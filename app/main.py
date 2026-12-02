"""HTTP endpoints for the Service Reliability Lab."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
LANDING_PAGE = Path(__file__).with_name("index.html").read_text(encoding="utf-8")


@app.get("/health")
def health() -> dict[str, str]:
    """Report that this process can serve HTTP requests."""
    return {"status": "ok"}


@app.get("/")
def home() -> HTMLResponse:
    """Serve the small local project landing page."""
    return HTMLResponse(content=LANDING_PAGE)
