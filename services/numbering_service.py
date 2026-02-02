from datetime import datetime
from storage.state_repo import StateRepo


class NumberingService:
    def __init__(self, repo: StateRepo):
        self.repo = repo

    def next_invoice_id(self) -> str:
        return self._next(kind="invoice")

    def next_receipt_id(self) -> str:
        return self._next(kind="receipt")

    def _next(self, kind: str) -> str:
        state = self.repo.load()
        year = datetime.now().year

        # reset per year (nice touch)
        if state["year"] != year:
            state = {"year": year, "invoice_next": 1, "receipt_next": 1}

        if kind == "invoice":
            n = state["invoice_next"]
            state["invoice_next"] = n + 1
            prefix = "INV"
        else:
            n = state["receipt_next"]
            state["receipt_next"] = n + 1
            prefix = "RCT"

        self.repo.save(state)
        return f"{prefix}-{year}-{n:04d}"
