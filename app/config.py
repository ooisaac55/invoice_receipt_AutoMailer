from dataclasses import dataclass
import os
from dotenv import load_dotenv

from app.exceptions import ConfigError


@dataclass(frozen=True)
class EmailConfig:
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_pass: str
    from_email: str
    from_name: str


def load_config() -> EmailConfig:
    load_dotenv()

    def need(key: str) -> str:
        value = os.getenv(key)
        if not value:
            raise ConfigError(f"Missing required env var: {key}")
        return value

    return EmailConfig(
        smtp_host=need("SMTP_HOST"),
        smtp_port=int(need("SMTP_PORT")),
        smtp_user=need("SMTP_USER"),
        smtp_pass=need("SMTP_PASS"),
        from_email=need("FROM_EMAIL"),
        from_name=os.getenv("FROM_NAME", "Auto-Mailer"),
    )
