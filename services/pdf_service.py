import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
from app.exceptions import PdfRenderError


class PdfService:
    async def _html_to_pdf(self, html: str, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            # Load HTML and wait for the DOM to be ready
            await page.set_content(html, wait_until="domcontentloaded")

            # Wait for fonts (prevents blank/unstyled output in some cases)
            await page.evaluate("document.fonts && document.fonts.ready")

            # Extra safety: ensure body exists and has rendered
            await page.wait_for_selector("body")

            await page.pdf(
                path=str(out_path),
                format="A4",
                print_background=True,
                margin={"top": "20mm", "bottom": "20mm", "left": "15mm", "right": "15mm"},
            )

            await browser.close()

    def render_pdf(self, html: str, out_path: Path) -> None:
        try:
            asyncio.run(self._html_to_pdf(html, out_path))
        except Exception as e:
            raise PdfRenderError(str(e)) from e
