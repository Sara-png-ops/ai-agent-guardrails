from fakes import agent, start
from guardrails import Guard, GuardrailError

start("STEP LIMIT", "research Acme with MAX_STEPS=5", "stops before step 6")
guard = Guard(max_steps=5)
try:
    agent.research("Acme", guard=guard)
except GuardrailError as e:
    print("Actual: guardrail activated:", e)
print("Result:", guard.summary())
