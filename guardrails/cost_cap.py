"""All amounts are ESTIMATES from list prices (checked December 2026), not invoices."""
import math
from .step_limit import GuardrailError

PRICES = {"claude-sonnet-5-6": (2.00, 10.00)}  # USD per million input, output tokens
SEARCH_USD = 0.008  # one Tavily basic search, pay-as-you-go

class CostCapReached(GuardrailError): pass

def token_cost(model, tokens_in, tokens_out):
    if model not in PRICES:
        raise CostCapReached(f"No price configured for '{model}', so the call is blocked.")
    price_in, price_out = PRICES[model]
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000

class CostCap:
    def __init__(self, cap):
        if not (math.isfinite(cap) and cap >= 0):
            raise ValueError("MAX_COST_USD must be a number of 0 or more")
        self.cap, self.spent = cap, 0.0

    def reserve(self, usd):
        """Book the worst case BEFORE a paid call."""
        if self.spent + usd > self.cap:
            raise CostCapReached(f"Cost cap reached: spent about ${self.spent:.4f}, next call could cost "
                                 f"${usd:.4f}, cap ${self.cap:.2f}. Paid call blocked.")
        self.spent += usd

    def settle(self, reserved, actual):
        self.spent += actual - reserved
