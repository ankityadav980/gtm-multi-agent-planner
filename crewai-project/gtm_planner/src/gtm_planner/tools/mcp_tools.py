import requests
from crewai.tools import tool

MCP_URL = "http://localhost:8000"


@tool("web_search")
def web_search(query: str) -> str:
    """Search Google through the MCP server. Input is a short search query.
    Returns titles, links and snippets."""
    response = requests.get(
        f"{MCP_URL}/web_search",
        params={"q": query, "num": 3},
        timeout=30,
    )
    response.raise_for_status()
    return response.text


@tool("save_citation")
def save_citation(title: str, url: str, snippet: str) -> str:
    """Save a source and get an evidence_id back.
    Call it once for every source you use."""
    response = requests.post(
        f"{MCP_URL}/save_citation",
        json={"title": title, "url": url, "snippet": snippet},
        timeout=30,
    )
    response.raise_for_status()
    return response.text