import pytest, agent
from guardrails import Guard, StepLimitExceeded

def test_exceeded():
    guard = Guard(max_steps=5)
    with pytest.raises(StepLimitExceeded):
        agent.research("Acme", guard=guard)
    assert guard.steps.used == 5

def test_within_limit():
    guard = Guard(max_steps=10)
    assert agent.research("Acme", guard=guard)["overview"]
    assert guard.steps.used == 10
