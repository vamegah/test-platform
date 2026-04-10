import pytest
from playwright.sync_api import Page, expect


@pytest.mark.usefixtures("page")
def test_example_title(page: Page, configured_base_url: str):
    page.goto(f"{configured_base_url}/dashboard")
    expect(page).to_have_title("Grid Validation Dashboard")
    expect(page.get_by_role("heading", name="Validation Control Center")).to_be_visible()
    expect(page.get_by_role("button", name="Run Regression Suite")).to_be_visible()
