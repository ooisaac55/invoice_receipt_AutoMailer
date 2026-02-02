from dataclasses import dataclass
from datetime import datetime


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


@dataclass(frozen=True)
class DocumentData:
    doc_id: str
    doc_type: str  # "invoice" or "receipt"
    amount: str
    issue_date: str
    due_or_paid_date: str
    created_at: str
