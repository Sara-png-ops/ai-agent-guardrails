"""Guard: the single gate every agent tool call goes through."""
import copy, json, logging, os
from datetime import datetime, timezone
from pathlib import Path

from .cost_cap import CostCap, CostCapReached, SEARCH_USD, token_cost
from .human_approval import ApprovalGate, ApprovalRequired
from .step_limit import GuardrailError, StepLimiter, StepLimitExceeded
from .tool_allowlist import ToolAllowlist, ToolNotAllowed

log = logging.getLogger("guardrails")

class Guard:
    """One Guard per task. Settings come from arguments or environment variables."""

    def __init__(self, max_steps=None, allowed=None, max_cost=None):
        env = os.getenv
        self.steps = StepLimiter(int(env("MAX_STEPS", "35") if max_steps is None else max_steps))
        if allowed is None:
            allowed = env("ALLOWED_TOOLS", "web_search,fetch_page,llm,send_email").split(",")
        self.tools = ToolAllowlist(allowed)
        self.cost = CostCap(float(env("MAX_COST_USD", "1.00") if max_cost is None else max_cost))
        self.gate = ApprovalGate()

    def record(self, event, **details):
        Path("logs").mkdir(exist_ok=True)
        entry = {"time": datetime.now(timezone.utc).isoformat(), "event": event, **details}
        with open("logs/audit.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def _admit(self, name):
        try:
            self.steps.take()  # rejected attempts count too, so retries cannot loop
            self.tools.check(name)
        except GuardrailError as e:
            self._blocked(name, e)
        self.record("tool", tool=name, step=self.steps.used)

    def _blocked(self, name, error):
        log.warning("BLOCKED %s: %s", name, error)
        self.record("blocked", tool=name, reason=str(error))
        raise error

    def _reserve(self, name, usd):
        try:
            self.cost.reserve(usd)
        except CostCapReached as e:
            self._blocked(name, e)

    def tool(self, name, fn, *args, cost=0.0):
        self._admit(name)
        if name not in self.gate.READ_ONLY:
            self._blocked(name, ApprovalRequired(f"'{name}' needs human approval. Use propose()."))
        self._reserve(name, cost)
        return fn(*args)

    def llm(self, model, count_tokens, send, max_tokens):
        self._admit("llm")
        try:
            tokens = count_tokens()
            worst = token_cost(model, tokens, max_tokens)
        except CostCapReached as e:
            self._blocked("llm", e)
        self._reserve("llm", worst)
        msg = send()  # if this raises, the worst case stays booked
        self.cost.settle(worst, token_cost(model, msg.usage.input_tokens, msg.usage.output_tokens))
        self.record("cost", estimated_total_usd=round(self.cost.spent, 6))
        return msg

    def propose(self, name, fn, **args):
        try:
            self.tools.check(name)
        except ToolNotAllowed as e:
            self._blocked(name, e)
        action = self.gate.request(name, fn, args)
        self.record("approval_pending", tool=name, args=action.args)
        return action

    def decide(self, action, approved):
        status = self.gate.resolve(action, approved)
        self.record("approval_" + status, tool=action.tool, args=action.args)
        if status != "approved":
            return None
        self._admit(action.tool)
        return action.fn(**copy.deepcopy(action.args))

    def summary(self):
        return (f"steps {self.steps.used}/{self.steps.maximum}, estimated cost "
                f"${self.cost.spent:.4f} of ${self.cost.cap:.2f}")
