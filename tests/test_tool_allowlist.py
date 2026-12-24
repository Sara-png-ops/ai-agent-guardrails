import pytest, agent
from guardrails import Guard, ToolNotAllowed

def test_allowed_tool_runs():
    assert Guard().tool("web_search", agent.search, "Acme")

def test_disallowed_tool_blocked_and_logged():
    ran = []
    with pytest.raises(ToolNotAllowed):
        Guard().tool("delete_files", ran.append, 1)
    assert not ran and '"blocked"' in open("logs/audit.jsonl").read()
