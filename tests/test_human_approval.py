import os, pytest, agent
from guardrails import Guard, ApprovalRequired

MAIL = dict(to="a@example.com", subject="s", body="b")

def test_blocked_without_approval():
    guard = Guard()
    guard.propose("send_email", agent.send_email, **MAIL)
    with pytest.raises(ApprovalRequired):
        guard.tool("send_email", agent.send_email, "a@example.com", "s", "b")
    assert not os.path.exists("outbox")

def test_approved_runs_exactly_once():
    guard = Guard()
    action = guard.propose("send_email", agent.send_email, **MAIL)
    assert "SIMULATED" in guard.decide(action, True)
    with pytest.raises(ApprovalRequired):
        guard.decide(action, True)
    assert len(os.listdir("outbox")) == 1

@pytest.mark.parametrize("answer", [False, None, "yes"])
def test_rejected_or_unclear_is_not_executed(answer):
    guard = Guard()
    assert guard.decide(guard.propose("send_email", agent.send_email, **MAIL), answer) is None
    assert not os.path.exists("outbox")
