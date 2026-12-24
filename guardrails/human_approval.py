import copy
from dataclasses import dataclass
from .step_limit import GuardrailError

class ApprovalRequired(GuardrailError): pass

@dataclass
class Pending:
    tool: str
    fn: object
    args: dict
    status: str = "pending"

class ApprovalGate:
    READ_ONLY = frozenset({"web_search", "fetch_page", "llm"})  # anything else is external

    def request(self, tool, fn, args):
        return Pending(tool, fn, copy.deepcopy(args))

    def resolve(self, action, approved):
        if action.status != "pending":
            raise ApprovalRequired("This action was already decided. Request approval again.")
        action.status = "approved" if approved is True else "rejected"  # only True approves
        return action.status
