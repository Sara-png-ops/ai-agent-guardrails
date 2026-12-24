import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "demos"))
import fakes

@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    for name in ("MAX_STEPS", "ALLOWED_TOOLS", "MAX_COST_USD"):
        monkeypatch.delenv(name, raising=False)
    fakes.install(monkeypatch.setattr)
