from app.config import load_config
from app.cli import CliApp

from services.input_service import InputService
from services.template_service import TemplateService
from services.pdf_service import PdfService
from services.email_service import EmailService
from services.numbering_service import NumberingService
from services.audit_service import AuditService

from storage.state_repo import StateRepo
from storage.audit_repo import AuditRepo
from storage import paths


def main() -> None:
    cfg = load_config()

    input_service = InputService()
    templates = TemplateService(paths.templates_dir())
    pdf = PdfService()
    emailer = EmailService(cfg)

    state_repo = StateRepo(paths.state_path())
    numbering = NumberingService(state_repo)

    audit_repo = AuditRepo(paths.audit_log_path())
    audit = AuditService(audit_repo)

    app = CliApp(
        cfg=cfg,
        input_service=input_service,
        templates=templates,
        pdf=pdf,
        emailer=emailer,
        numbering=numbering,
        audit=audit,
    )
    app.run()


if __name__ == "__main__":
    main()
