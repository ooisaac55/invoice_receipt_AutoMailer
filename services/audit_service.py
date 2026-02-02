from models.audit_event import AuditEvent
from storage.audit_repo import AuditRepo


class AuditService:
    def __init__(self, repo: AuditRepo):
        self.repo = repo

    def log(self, event: AuditEvent) -> None:
        self.repo.append(event)
