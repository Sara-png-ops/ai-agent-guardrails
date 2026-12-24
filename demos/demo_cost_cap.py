from fakes import Model, agent, start
from guardrails import Guard, GuardrailError

start("COST CAP", "research Acme with a $0.15 cap", "second model call blocked")
guard = Guard(max_cost=0.15)
try:
    agent.research("Acme", guard=guard)
except GuardrailError as e:
    print("Actual: guardrail activated:", e)
print(f"Result: model calls made = {Model.calls}; {guard.summary()}")
