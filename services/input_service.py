import re
from dataclasses import dataclass
from rich.prompt import Prompt

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass(frozen=True)
class InvoiceInputs:
    amount: str
    issue_date: str
    due_date: str


@dataclass(frozen=True)
class ReceiptInputs:
    amount: str
    issue_date: str
    paid_date: str


class InputService:
    def ask_required(self, label: str) -> str:
        while True:
            v = (Prompt.ask(label) or "").strip()
            if v:
                return v

    def ask_email(self, label: str) -> str:
        while True:
            v = self.ask_required(label)
            if EMAIL_RE.match(v):
                return v
            print("Invalid email format.")

    def ask_amount(self, label: str) -> str:
        while True:
            v = self.ask_required(label)
            try:
                x = float(v)
                if x < 0:
                    raise ValueError
                return f"{x:.2f}"
            except ValueError:
                print("Amount must be a positive number (e.g., 120.50).")

    def ask_date(self, label: str) -> str:
        while True:
            v = self.ask_required(label)
            if DATE_RE.match(v):
                return v
            print("Date must be YYYY-MM-DD.")

    def ask_optional(self, label: str) -> str:
        return (Prompt.ask(label, default="") or "").strip()
