from pathlib import Path


def project_root() -> Path:
    return Path.cwd()


def templates_dir() -> Path:
    return project_root() / "templates"


def output_dir() -> Path:
    d = project_root() / "output"
    d.mkdir(parents=True, exist_ok=True)
    return d


def invoices_dir() -> Path:
    d = output_dir() / "invoices"
    d.mkdir(parents=True, exist_ok=True)
    return d


def receipts_dir() -> Path:
    d = output_dir() / "receipts"
    d.mkdir(parents=True, exist_ok=True)
    return d


def audit_log_path() -> Path:
    return project_root() / "audit_log.csv"


def state_path() -> Path:
    return project_root() / "state.json"
