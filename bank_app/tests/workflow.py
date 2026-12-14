"""Run explicitly against an empty, disposable SQL Server instance."""

import shutil

import pytest
import requests
from playwright.sync_api import expect, sync_playwright


SERVER = "http://127.0.0.1:5017"
BANKS = f"{SERVER}/api/banks"


@pytest.fixture
def page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
        try:
            yield browser.new_page(base_url=SERVER)
        finally:
            browser.close()


def list_banks():
    response = requests.get(BANKS, timeout=10)
    assert response.status_code == 200
    return response.json()


def test_browser_and_api_share_saved_banks(page):
    assert list_banks() == [], "Use a fresh test database on the test server."
    page.goto("/banks")
    expect(page.get_by_text("No banks yet")).to_be_visible()

    # Create through the form, then verify the committed row over HTTP.
    page.get_by_role("link", name="+ Add bank").click()
    page.get_by_label("Bank name").fill(" O'Brien Bank ")
    page.get_by_label("Location").fill("Αθήνα")
    page.get_by_role("button", name="Add bank").click()
    expect(page.locator("h1")).to_have_text("O'Brien Bank")
    first_id = int(page.url.split("/")[-1])
    first = {"id": first_id, "name": "O'Brien Bank", "location": "Αθήνα"}
    page.reload()
    assert list_banks() == [first]

    # Create a namesake through the API. Select by ID to avoid ambiguity.
    response = requests.post(
        BANKS, json={"name": first["name"], "location": "Patras"}, timeout=10
    )
    assert response.status_code == 201
    second = response.json()
    second_id = second["id"]
    assert second_id != first_id
    page.goto("/banks")
    expect(page.locator("tbody tr")).to_have_count(2)
    page.locator(f'a[href="/banks/{second_id}"]').click()
    expect(page.locator("dl")).to_contain_text("Patras")

    # A rejected edit must preserve the input and both stored records.
    page.get_by_text("Edit bank").click()
    page.get_by_label("Bank name").fill("Island Bank")
    page.get_by_label("Location").fill("  ")
    page.get_by_role("button", name="Save changes").click()
    expect(page.get_by_text("Location is required.")).to_be_visible()
    expect(page.get_by_label("Bank name")).to_have_value("Island Bank")
    assert list_banks() == [first, second]

    page.get_by_label("Location").fill("Crete")
    page.get_by_role("button", name="Save changes").click()
    expect(page.locator("h1")).to_have_text("Island Bank")
    second = {"id": second_id, "name": "Island Bank", "location": "Crete"}
    assert list_banks() == [first, second]

    # Update via the API and check both fields in the browser.
    changes = {"name": "Harbour Bank", "location": "Piraeus"}
    response = requests.put(f"{BANKS}/{first_id}", json=changes, timeout=10)
    assert response.status_code == 200
    first = {"id": first_id, **changes}
    assert response.json() == first
    page.goto(f"/banks/{first_id}")
    expect(page.locator("h1")).to_have_text(first["name"])
    expect(page.locator("dl")).to_contain_text(first["location"])

    # Cancel once, then confirm. Only the selected row should disappear.
    page.get_by_text("Delete bank").click()
    page.get_by_text("Cancel").click()
    expect(page.locator("h1")).to_have_text(first["name"])
    assert list_banks() == [first, second]
    page.get_by_text("Delete bank").click()
    page.get_by_role("button", name="Delete bank").click()
    expect(page).to_have_url(f"{SERVER}/banks")
    assert requests.get(f"{BANKS}/{first_id}", timeout=10).status_code == 404
    assert list_banks() == [second]

    # Delete through the API while the browser still has an edit form open.
    page.goto(f"/banks/{second_id}/edit")
    expect(page.get_by_label("Location")).to_have_value("Crete")
    assert requests.delete(f"{BANKS}/{second_id}", timeout=10).status_code == 204
    page.get_by_role("button", name="Save changes").click()
    expect(page.locator("h1")).to_have_text("Bank not found")
    page.get_by_text("Bank directory").click()
    expect(page.get_by_text("No banks yet")).to_be_visible()
    assert list_banks() == []
