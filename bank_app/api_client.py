"""Exercise the local bank API from a separate Python process."""

import requests


BANKS_URL = "http://127.0.0.1:5000/api/banks"


def send(method, url, expected_status, data=None):
    """Check the exact status, including the expected 404 after deletion."""
    response = requests.request(method, url, json=data, timeout=10, allow_redirects=False)
    print(f"{method} {url} -> {response.status_code}")
    if response.status_code != expected_status:
        raise RuntimeError(f"Expected HTTP {expected_status}, got {response.status_code}.")

    if expected_status == 204:
        if response.content:
            raise RuntimeError("Expected an empty response after deletion.")
        return None

    return response.json()


def main():
    original = {"name": "API Test Bank", "location": "Athens"}
    created = send("POST", BANKS_URL, 201, original)

    # Only use an ID from a successful creation with the expected fields.
    bank_id = created.get("id") if isinstance(created, dict) else None
    if type(bank_id) is not int or bank_id < 1 or created != {"id": bank_id, **original}:
        raise RuntimeError("Creation did not return the expected bank and ID.")

    url = f"{BANKS_URL}/{bank_id}"
    try:
        if send("GET", url, 200) != created:
            raise RuntimeError("The saved bank differs from the creation response.")

        changes = {"name": "Updated Test Bank", "location": "Patras"}
        expected = {"id": bank_id, **changes}
        if send("PUT", url, 200, changes) != expected:
            raise RuntimeError("The update returned unexpected fields or ID.")

        # Read again to verify that the update persisted.
        if send("GET", url, 200) != expected:
            raise RuntimeError("The updated bank did not persist.")
    finally:
        # Attempt cleanup even if a read or update failed.
        send("DELETE", url, 204)

    if send("GET", url, 404) != {"errors": {"id": "Bank not found."}}:
        raise RuntimeError("Expected the missing bank error after deletion.")
    print("All CRUD checks passed.")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, RuntimeError) as error:
        raise SystemExit(f"API check failed: {error}") from error
