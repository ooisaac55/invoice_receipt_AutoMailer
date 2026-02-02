from dataclasses import dataclass


@dataclass(frozen=True)
class AuditEvent:
    timestamp: str
    doc_type: str
    doc_id: str
    recipient: str
    pdf_path: str
    status: str        # SUCCESS / FAIL
    error_message: str # blank on success
