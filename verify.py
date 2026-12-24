"""Runs tests and demos, saving their real output."""
import subprocess, sys
from datetime import date
from pathlib import Path

def run(*cmd):
    p = subprocess.run([sys.executable, *cmd], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

code, out = run("-m", "pytest", "-v", "-p", "no:cacheprovider")
Path("results/test_results.md").write_text(f"# Test results ({date.today()})\n\n```\n{out}```\n")
print(out)
for demo in sorted(Path("demos").glob("demo_*.py")):
    c, text = run(str(demo))
    Path(f"demos/{demo.stem}_output.txt").write_text(text)
    print(text)
    code = code or c
sys.exit(code)
