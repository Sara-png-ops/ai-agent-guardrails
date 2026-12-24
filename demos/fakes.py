"""SIMULATED search, webpages and model. The real agent and guardrails run on top."""
import json, os, sys, tempfile
from types import SimpleNamespace as NS
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import agent

TEXT = "Acme Tools makes industrial drills for construction firms across the region."
CLAIM = {"text": "Acme Tools makes industrial drills.", "evidence": [{"source": 1, "quote": TEXT}]}
BRIEF = {"overview": [CLAIM, {**CLAIM, "text": "Acme has 500 staff."}], "products": [CLAIM],
         "customers": [CLAIM], "gaps": [], "growth": [
             {"idea": "Rent drills", "rationale": "Construction demand",
              "assumption": "Firms will rent", "sources": [1, 99]}] * 3}

class Model:
    calls = 0
    def __init__(self, **kw):
        self.messages = self
    def count_tokens(self, **kw):
        return NS(input_tokens=10_000)
    def create(self, **kw):
        Model.calls += 1
        first = "results" in json.loads(kw["messages"][0]["content"])
        data = {"url": "https://acme.example/"} if first else BRIEF
        return NS(stop_reason="end_turn", usage=NS(input_tokens=10_000, output_tokens=1_000),
                  content=[NS(type="text", text=json.dumps(data))])

def install(patch=setattr):
    Model.calls = 0
    patch(agent, "search", lambda q: [{"url": "https://acme.example/", "title": "Acme", "content": TEXT}])
    patch(agent, "fetch", lambda url: (TEXT, []))
    patch(agent, "Anthropic", Model)

def start(title, task, expected):
    install()
    os.chdir(tempfile.mkdtemp())
    print(f"{title} (SIMULATED services)\nInput task: {task}\nExpected: {expected}")
