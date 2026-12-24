import os
from fakes import agent, start
from guardrails import Guard

start("HUMAN APPROVAL", "email two recipients; approve one, reject one", "only the approved one is written")
guard = Guard()
for to, ok in [("approve@example.com", True), ("reject@example.com", False)]:
    action = guard.propose("send_email", agent.send_email, to=to, subject="Brief", body="Hello")
    print("Pending request:", action.args)
    print("Outbox before decision:", os.listdir("outbox") if os.path.exists("outbox") else [])
    print(f"Scripted decision: {'approve' if ok else 'reject'} ->", guard.decide(action, ok) or "not executed")
print("Result: outbox files =", os.listdir("outbox"))
