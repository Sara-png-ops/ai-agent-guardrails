class GuardrailError(RuntimeError):
    """Base class: a guardrail stopped an action."""

class StepLimitExceeded(GuardrailError): pass

class StepLimiter:
    def __init__(self, maximum):
        if maximum < 0:
            raise ValueError("MAX_STEPS cannot be negative")
        self.maximum, self.used = maximum, 0

    def take(self):
        if self.used >= self.maximum:
            raise StepLimitExceeded(f"Step limit exceeded: all {self.maximum} steps are used. Execution stopped.")
        self.used += 1
