import json
from datetime import datetime, timezone
from pydantic import BaseModel
import os
from bs4 import BeautifulSoup
from pathlib import Path
 

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

# Read keys from ~/gtm-capstone/.env
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")

app = FastAPI(title="GTM Research MCP Server")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/web_search")
def web_search(q: str, num: int = 5):
    if not SERPAPI_API_KEY:
        raise HTTPException(status_code=500, detail="SERPAPI_API_KEY is missing")

    response = requests.get(
        "https://serpapi.com/search.json",
        params={"engine": "google", "q": q, "num": num, "api_key": SERPAPI_API_KEY},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()

    results = [
        {
            "title": item.get("title"),
            "link": item.get("link"),
            "snippet": item.get("snippet"),
        }
        for item in data.get("organic_results", [])
    ]
    return {"query": q, "results": results}
@app.get("/fetch_page")
def fetch_page(url: str, max_chars: int = 3000):
    try:
        response = requests.get(
            url, timeout=20, headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Could not fetch page: {e}")

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()

    text = " ".join(soup.get_text(separator=" ").split())
    return {"url": url, "text": text[:max_chars]}

CITATIONS_FILE = Path(__file__).resolve().parent / "citations.json"


class Citation(BaseModel):
    title: str
    url: str
    snippet: str = ""


def load_citations():
    if CITATIONS_FILE.exists():
        return json.loads(CITATIONS_FILE.read_text())
    return []


@app.post("/save_citation")
def save_citation(c: Citation):
    citations = load_citations()
    record = {
        "evidence_id": f"E{len(citations) + 1:03d}",
        "title": c.title,
        "url": c.url,
        "snippet": c.snippet,
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }
    citations.append(record)
    CITATIONS_FILE.write_text(json.dumps(citations, indent=2))
    return record


@app.get("/citations")
def list_citations():
    return load_citations()