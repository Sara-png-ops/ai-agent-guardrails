# Test results (2026-12-24)

```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python
rootdir: /mnt/user-data/outputs/agent-guardrails
plugins: platformdirs-4.13.0, anyio-4.16.0
collecting ... collected 18 items

tests/test_cost_cap.py::test_cap_blocks_further_paid_calls PASSED        [  5%]
tests/test_cost_cap.py::test_within_cap PASSED                           [ 11%]
tests/test_cost_cap.py::test_unknown_price_fails_safe PASSED             [ 16%]
tests/test_cost_cap.py::test_invalid_budget_rejected[nan] PASSED         [ 22%]
tests/test_cost_cap.py::test_invalid_budget_rejected[inf] PASSED         [ 27%]
tests/test_cost_cap.py::test_invalid_budget_rejected[-1] PASSED          [ 33%]
tests/test_cost_cap.py::test_invalid_budget_rejected[abc] PASSED         [ 38%]
tests/test_human_approval.py::test_blocked_without_approval PASSED       [ 44%]
tests/test_human_approval.py::test_approved_runs_exactly_once PASSED     [ 50%]
tests/test_human_approval.py::test_rejected_or_unclear_is_not_executed[False] PASSED [ 55%]
tests/test_human_approval.py::test_rejected_or_unclear_is_not_executed[None] PASSED [ 61%]
tests/test_human_approval.py::test_rejected_or_unclear_is_not_executed[yes] PASSED [ 66%]
tests/test_integration.py::test_combined PASSED                          [ 72%]
tests/test_integration.py::test_allowlist_applies_to_the_agent PASSED    [ 77%]
tests/test_step_limit.py::test_exceeded PASSED                           [ 83%]
tests/test_step_limit.py::test_within_limit PASSED                       [ 88%]
tests/test_tool_allowlist.py::test_allowed_tool_runs PASSED              [ 94%]
tests/test_tool_allowlist.py::test_disallowed_tool_blocked_and_logged PASSED [100%]

============================== 18 passed in 0.08s ==============================
```
