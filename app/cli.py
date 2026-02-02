from dataclasses import dataclass
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm

from app.config import EmailConfig
from models.customer import Customer
from models.document import DocumentData, now_iso
from models.audit_event import AuditEvent

from services.input_service import InputService
from services.template_service import TemplateService
from services.pdf_service import PdfService
from services.email_service import EmailService
from services.numbering_service import NumberingService
from services.audit_service import AuditService

from storage import paths


@dataclass
class CliApp:
    cfg: EmailConfig
    input_service: InputService
    templates: TemplateService
    pdf: PdfService
    emailer: EmailService
    numbering: NumberingService
    audit: AuditService

    console: Console = Console()

    def run(self) -> None:
        self.console.print(Panel("[bold cyan]Welcome to Auto-Mailer v1.0 | Developed by Isaaco [/bold cyan]\nGenerate and email invoices/receipts securely.", expand=False))

        while True:
            self.console.print("\n[bold]What would you like to do today?[/bold]")
            self.console.print("[green]1)[/green] Build and send invoice")
            self.console.print("[green]2)[/green] Build and send receipt")
            self.console.print("[red]3)[/red] Quit")

            choice = Prompt.ask("Select option", choices=["1", "2", "3"], default="3")
            if choice == "3":
                self.console.print("[bold green]Goodbye![/bold green]")
                return

            if choice == "1":
                self._invoice_flow()
            else:
                self._receipt_flow()

    def _ask_customer(self) -> Customer:
        name = self.input_service.ask_required("Customer name")
        email = self.input_service.ask_email("Customer email (recipient)")
        phone = self.input_service.ask_optional("Phone (optional)")
        address = self.input_service.ask_required("Address")
        zip_code = self.input_service.ask_optional("ZIP code (optional)")
        return Customer(name=name, email=email, phone=phone, address=address, zip_code=zip_code)

    def _preview_table(self, *, doc: DocumentData, customer: Customer, pdf_path: Path, subject: str, body: str) -> None:
        t = Table(title="Preview", show_lines=True)
        t.add_column("Field", style="bold")
        t.add_column("Value", overflow="fold")

        t.add_row("Doc Type", doc.doc_type)
        t.add_row("Doc ID", doc.doc_id)
        t.add_row("Recipient", customer.email)
        t.add_row("Customer", customer.name)
        t.add_row("Amount", doc.amount)
        t.add_row("PDF Path", str(pdf_path))
        t.add_row("Email Subject", subject)
        t.add_row("Email Body", body)

        self.console.print(t)

    def _invoice_flow(self) -> None:
        customer = self._ask_customer()
        amount = self.input_service.ask_amount("Invoice amount")
        issue_date = self.input_service.ask_date("Issue date (YYYY-MM-DD)")
        due_date = self.input_service.ask_date("Due date (YYYY-MM-DD)")

        doc_id = self.numbering.next_invoice_id()
        doc = DocumentData(
            doc_id=doc_id,
            doc_type="invoice",
            amount=amount,
            issue_date=issue_date,
            due_or_paid_date=due_date,
            created_at=now_iso(),
        )

        subject = f"Invoice {doc_id}"
        pdf_path = paths.invoices_dir() / f"{doc_id}.pdf"

        self._generate_and_send(
            customer=customer,
            doc=doc,
            html_template="invoice.html",
            email_template="email_invoice.txt",
            subject=subject,
            pdf_path=pdf_path,
        )

    def _receipt_flow(self) -> None:
        customer = self._ask_customer()
        amount = self.input_service.ask_amount("Payment amount")
        issue_date = self.input_service.ask_date("Issue date (YYYY-MM-DD)")
        paid_date = self.input_service.ask_date("Payment date (YYYY-MM-DD)")

        doc_id = self.numbering.next_receipt_id()
        doc = DocumentData(
            doc_id=doc_id,
            doc_type="receipt",
            amount=amount,
            issue_date=issue_date,
            due_or_paid_date=paid_date,
            created_at=now_iso(),
        )

        subject = f"Payment Receipt {doc_id}"
        pdf_path = paths.receipts_dir() / f"{doc_id}.pdf"

        self._generate_and_send(
            customer=customer,
            doc=doc,
            html_template="receipt.html",
            email_template="email_receipt.txt",
            subject=subject,
            pdf_path=pdf_path,
        )

    def _generate_and_send(
        self,
        *,
        customer: Customer,
        doc: DocumentData,
        html_template: str,
        email_template: str,
        subject: str,
        pdf_path: Path,
    ) -> None:
        context = {
            "doc": doc,
            "customer": customer,
            "company_name": self.cfg.from_name,
        }

        try:
            self.console.print("[yellow]Rendering templates...[/yellow]")
            html = self.templates.render(html_template, context)
            (paths.output_dir() / "debug").mkdir(parents=True, exist_ok=True)
            debug_html_path = paths.output_dir() / "debug" / f"{doc.doc_id}.html"
            debug_html_path.write_text(html, encoding="utf-8")
            self.console.print(f"[cyan]Saved debug HTML:[/cyan] {debug_html_path}")
            body = self.templates.render(email_template, context)

            self.console.print("[yellow]Generating PDF...[/yellow]")
            self.pdf.render_pdf(html, pdf_path)

            self._preview_table(doc=doc, customer=customer, pdf_path=pdf_path, subject=subject, body=body)

            dry_run = Confirm.ask("Dry run (generate + preview only, no send)?", default=False)
            send_now = Confirm.ask("Send email now?", default=True) if not dry_run else False

            msg = self.emailer.build_message(
                to_email=customer.email,
                subject=subject,
                body_text=body,
                attachment_path=pdf_path,
            )

            self.emailer.send(msg, dry_run=(dry_run or not send_now))

            self.audit.log(AuditEvent(
                timestamp=now_iso(),
                doc_type=doc.doc_type,
                doc_id=doc.doc_id,
                recipient=customer.email,
                pdf_path=str(pdf_path),
                status="SUCCESS",
                error_message="",
            ))

            if dry_run:
                self.console.print("[bold cyan]Dry run complete.[/bold cyan] PDF generated and previewed (not sent).")
            elif send_now:
                self.console.print("[bold green]Sent successfully ✅[/bold green]")
            else:
                self.console.print("[green]PDF generated. Email not sent (canceled).[/green]")

        except Exception as e:
            self.audit.log(AuditEvent(
                timestamp=now_iso(),
                doc_type=doc.doc_type,
                doc_id=doc.doc_id,
                recipient=customer.email,
                pdf_path="",
                status="FAIL",
                error_message=str(e),
            ))
            self.console.print(f"[bold red]Failed ❌[/bold red] {e}")
