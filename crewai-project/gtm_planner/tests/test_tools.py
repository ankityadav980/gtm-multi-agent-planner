from pathlib import Path
from unittest.mock import MagicMock, patch

import yaml

from gtm_planner.tools.mcp_tools import save_citation, web_search

CONFIG = Path("src/gtm_planner/crews/gtm_crew/config")


def fake_response(text):
    r = MagicMock()
    r.text = text
    r.raise_for_status.return_value = None
    return r


def test_web_search_returns_server_text():
    with patch("gtm_planner.tools.mcp_tools.requests.get") as get:
        get.return_value = fake_response('{"results": []}')
        out = web_search.run(query="note taking apps")
    assert "results" in out
    assert get.call_args.kwargs["params"]["q"] == "note taking apps"


def test_save_citation_sends_all_fields():
    with patch("gtm_planner.tools.mcp_tools.requests.post") as post:
        post.return_value = fake_response('{"evidence_id": "E002"}')
        out = save_citation.run(title="T", url="https://x.com", snippet="s")
    assert "E002" in out
    assert post.call_args.kwargs["json"]["url"] == "https://x.com"


def test_scenario_four_agents_and_four_tasks_match():
    agents = yaml.safe_load((CONFIG / "agents.yaml").read_text())
    tasks = yaml.safe_load((CONFIG / "tasks.yaml").read_text())
    assert set(agents) == {
        "head_planner", "research_agent", "analyst_agent", "strategy_agent"
    }
    assert len(tasks) == 4
    for task in tasks.values():
        assert task["agent"] in agents