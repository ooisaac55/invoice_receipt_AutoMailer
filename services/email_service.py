import mimetypes
import smtplib
import ssl, certifi
from email.message import EmailMessage
from pathlib import Path

from app.config import EmailConfig
from app.exceptions import EmailSendError


class EmailService:
    def __init__(self, cfg: EmailConfig):
        self.cfg = cfg

    def build_message(self, *, to_email: str, subject: str, body_text: str, attachment_path: Path) -> EmailMessage:
        msg = EmailMessage()
        msg["From"] = f"{self.cfg.from_name} <{self.cfg.from_email}>"
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(body_text)

        ctype, _ = mimetypes.guess_type(str(attachment_path))
        if not ctype:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)

        msg.add_attachment(
            attachment_path.read_bytes(),
            maintype=maintype,
            subtype=subtype,
            filename=attachment_path.name,
        )
        return msg

    def send(self, msg: EmailMessage, *, dry_run: bool) -> None:
        if dry_run:
            return

        host = self.cfg.smtp_host
        port = int(self.cfg.smtp_port)

        # This uses OS trust store and validates certificates (recommended)
        context = ssl.create_default_context()

        try:
            
            if port == 465:
                self._send_ssl(host, port, msg, context)
                return

            if port == 587:
                self._send_starttls(host, port, msg, context)
                return

            
            try:
                self._send_starttls(host, port, msg, context)
            except Exception:
                self._send_ssl(host, port, msg, context)

        except Exception as e:
            raise EmailSendError(str(e)) from e

    def _send_starttls(self, host: str, port: int, msg: EmailMessage, context: ssl.SSLContext) -> None:
        with smtplib.SMTP(host, port, timeout=30) as server:
            server.ehlo()
            # Only start TLS if supported
            if server.has_extn("starttls"):
                # Some older Pythons/servers may ignore context=; safe to pass anyway.
                server.starttls(context=context)
                server.ehlo()
            else:
                raise EmailSendError(f"Server does not support STARTTLS on {host}:{port}")

            server.login(self.cfg.smtp_user, self.cfg.smtp_pass)
            server.send_message(msg)

    def _send_ssl(self, host: str, port: int, msg: EmailMessage, context: ssl.SSLContext) -> None:
        # context= ensures proper certificate validation
        with smtplib.SMTP_SSL(host, port, context=context, timeout=60) as server:
            server.login(self.cfg.smtp_user, self.cfg.smtp_pass)
            server.send_message(msg)


    def build_ssl_context() -> ssl.SSLContext:
        ctx = ssl.create_default_context(cafile=certifi.where())
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        return ctx