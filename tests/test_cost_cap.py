import pytest, agent, fakes
from guardrails import Guard, CostCapReached

def test_cap_blocks_further_paid_calls():
    with pytest.raises(CostCapReached):
        agent.research("Acme", guard=Guard(max_cost=0.15))
    assert fakes.Model.calls == 1

def test_within_cap():
    guard = Guard(max_cost=1)
    agent.research("Acme", guard=guard)
    assert guard.cost.spent == pytest.approx(6 * 0.008 + 2 * 0.03)

def test_unknown_price_fails_safe(monkeypatch):
    monkeypatch.setattr(agent, "MODEL", "unknown-model")
    with pytest.raises(CostCapReached):
        agent.research("Acme", guard=Guard())
    assert fakes.Model.calls == 0

@pytest.mark.parametrize("bad", ["nan", "inf", "-1", "abc"])
def test_invalid_budget_rejected(bad):
    with pytest.raises(ValueError):
        Guard(max_cost=bad)
