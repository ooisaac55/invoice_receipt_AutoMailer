from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape


class TemplateService:
    def __init__(self, templates_dir: Path):
        self.env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(["html", "xml"])
        )

    def render(self, template_name: str, context: dict) -> str:
        return self.env.get_template(template_name).render(**context)
