from services.template_service import TemplateService
from pathlib import Path


def test_template_renders_customer_name(tmp_path):
    template_dir = tmp_path
    file = template_dir / "test.html"

    file.write_text("Hello {{ customer.name }}")

    service = TemplateService(template_dir)

    html = service.render(
        "test.html",
        {"customer": {"name": "John"}}
    )

    assert "Hello John" in html
