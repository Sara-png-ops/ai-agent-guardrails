import os, pytest, agent
from guardrails import Guard, StepLimitExceeded, ToolNotAllowed

def test_combined():
    guard = Guard(max_steps=11, max_cost=1)
    result = agent.research("Acme", guard=guard)
    assert len(result["overview"]) == 1              # unsupported figure removed
    assert result["growth"][0]["sources"] == [1]     # unknown citation removed
    mail = dict(to="a@example.com", subject="s", body="b")
    first = guard.propose("send_email", agent.send_email, **mail)
    second = guard.propose("send_email", agent.send_email, **mail)
    assert guard.decide(first, True)                 # step 11
    with pytest.raises(StepLimitExceeded):           # approval cannot bypass the limit
        guard.decide(second, True)
    assert len(os.listdir("outbox")) == 1

def test_allowlist_applies_to_the_agent():
    with pytest.raises(ToolNotAllowed):
        agent.research("Acme", guard=Guard(allowed=["web_search", "llm"]))
