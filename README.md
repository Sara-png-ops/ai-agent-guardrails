# Business Research Agent with Guardrails

The agent researches a company and writes a cited one-page brief. It can also "email"
the brief (**simulated**: written to `outbox/`, never sent).

## Why guardrails
An agent spends money, reads untrusted webpages and can act on the outside world.
Limits enforced in code hold even if the model or a webpage says otherwise.

## Architecture
`main.py` / `app.py` -> `agent.py` -> `guardrails.Guard` -> tools
(`web_search`, `fetch_page`, `llm`, `send_email`). One `Guard` covers one task.

| Guardrail | How it prevents runaway behaviour |
|---|---|
| Step limit | Every tool attempt counts, including rejected ones. At the limit, nothing else runs. |
| Allowlist | Unlisted tools are refused and logged. |
| Cost cap | The worst case of a paid call is booked before it runs, then adjusted to reported usage. Unknown pricing blocks the call. |
| Human approval | Any tool not marked read-only needs an explicit, single-use approval of the exact content shown. |

Decisions are logged to `logs/audit.jsonl`, which includes email content.

## Install and configure (Python 3.10+)
    pip install -r requirements.txt
    cp .env.example .env      # fill in keys, never commit this file
    set -a; source .env; set +a   # macOS/Linux; on Windows set the variables manually

`MAX_STEPS`, `MAX_COST_USD` and `ALLOWED_TOOLS` control the limits.

## Run
    python main.py "Company name" --email you@example.com
    streamlit run app.py
    python demos/demo_step_limit.py     # also _allowed_tools, _cost_cap, _human_approval
    python -m pytest                    # offline tests
    python verify.py                    # tests and demos, saves outputs

## Test results
See `results/test_results.md`. Latest: 18 passed in 0.08s, with mocked services.

## Limitations and next steps
- Costs are **estimates** from December 2026 list prices in `guardrails/cost_cap.py`
  ($2/$10 per million tokens; $0.008 per search). Your invoice may differ. Token counts
  before a call are the provider's estimate, so the cap is not an absolute guarantee.
- The guard is not a sandbox: code that calls a tool function directly skips it.
  New tools must be called through `Guard`.
- A step is one tool call, not each HTTP redirect or robots.txt request.
- Limits reset for each task; there is no daily or per-user budget, and no login on approvals.
- Only simulated external actions exist. Tests and demos never call live APIs.
- Next: persistent budgets, authenticated approvers, a real email provider behind the same gate.
