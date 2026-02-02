import csv
from pathlib import Path
from typing import List

from models.audit_event import AuditEvent


class AuditRepo:
    def __init__(self, path: Path):
        self.path = path
        self.columns: List[str] = [
            "timestamp",
            "doc_type",
            "doc_id",
            "recipient",
            "pdf_path",
            "status",
            "error_message",
        ]

    def append(self, event: AuditEvent) -> None:
        is_new = not self.path.exists()
        with self.path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.columns)
            if is_new:
                writer.writeheader()
            writer.writerow({k: getattr(event, k) for k in self.columns})
