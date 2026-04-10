import pytest
from pathlib import Path

import axe_selenium_python
from playwright.sync_api import Page, expect


@pytest.mark.usefixtures("page")
def test_accessibility_dashboard(page: Page, configured_base_url: str):
    page.goto(f"{configured_base_url}/dashboard")
    expect(page.get_by_role("main")).to_be_visible()
    expect(page.get_by_role("navigation", name="Primary")).to_be_visible()
    expect(page.locator("img[alt]")).to_have_count(1)
    expect(page.get_by_label("Environment")).to_be_visible()
    expect(page.get_by_role("button", name="Run Regression Suite")).to_be_visible()

    axe_root = Path(axe_selenium_python.__file__).resolve().parent
    axe_script = (axe_root / "node_modules" / "axe-core" / "axe.min.js").read_text(
        encoding="utf-8"
    )
    page.add_script_tag(content=axe_script)
    results = page.evaluate(
        """async () => {
            return await axe.run(document, {
                runOnly: {
                    type: 'tag',
                    values: ['wcag2a', 'wcag2aa']
                }
            });
        }"""
    )
    assert results["violations"] == []
