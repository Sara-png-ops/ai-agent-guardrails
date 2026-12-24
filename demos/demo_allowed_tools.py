from fakes import agent, start
from guardrails import Guard, GuardrailError

start("TOOL ALLOWLIST", "call web_search, then delete_files", "first runs, second rejected")
guard = Guard()
print("Actual allowed call:", guard.tool("web_search", agent.search, "Acme")[0]["title"])
ran = []
try:
    guard.tool("delete_files", ran.append, "x")
except GuardrailError as e:
    print("Actual: guardrail activated:", e)
print("Result: disallowed function executed =", bool(ran))
