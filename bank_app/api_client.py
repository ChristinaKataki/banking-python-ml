"""Reusable bank API functions and a runnable CRUD demonstration."""

import requests


BANKS_URL = "http://127.0.0.1:5000/api/banks"


def _send(method, url, expected_status, data=None):
    """Keep the original response available to callers on HTTP errors."""
    response = requests.request(method, url, json=data, timeout=10, allow_redirects=False)
    response.raise_for_status()
    if response.status_code != expected_status:
        raise RuntimeError(f"{method} {url} expected {expected_status}, got {response.status_code}.")
    return response


def get_banks() -> list[dict]:
    return _send("GET", BANKS_URL, 200).json()


def get_bank(bank_id: int) -> dict:
    return _send("GET", f"{BANKS_URL}/{bank_id}", 200).json()


def create_bank(name: str, location: str) -> dict:
    data = {"name": name, "location": location}
    return _send("POST", BANKS_URL, 201, data).json()


def update_bank(bank_id: int, name: str, location: str) -> dict:
    data = {"name": name, "location": location}
    return _send("PUT", f"{BANKS_URL}/{bank_id}", 200, data).json()


def delete_bank(bank_id: int) -> None:
    response = _send("DELETE", f"{BANKS_URL}/{bank_id}", 204)
    if response.content:
        raise RuntimeError("Expected an empty response after deletion.")


def main():
    """Demonstrate all five functions using one temporary bank."""
    original = {"name": "API Test Bank", "location": "Athens"}
    created = create_bank(**original)

    # Only use an ID from a successful creation with the expected fields.
    bank_id = created.get("id") if isinstance(created, dict) else None
    if type(bank_id) is not int or bank_id < 1 or created != {"id": bank_id, **original}:
        raise RuntimeError("Creation did not return the expected bank and ID.")

    try:
        print(f"Created test bank {bank_id}.")
        if created not in get_banks():
            raise RuntimeError("The new bank is missing from the list.")
        if get_bank(bank_id) != created:
            raise RuntimeError("The saved bank differs from the creation response.")
        print("Verified the list and individual record.")

        changes = {"name": "Updated Test Bank", "location": "Patras"}
        expected = {"id": bank_id, **changes}
        if update_bank(bank_id, **changes) != expected:
            raise RuntimeError("The update returned unexpected fields or ID.")
        if get_bank(bank_id) != expected:
            raise RuntimeError("The updated bank did not persist.")
        print("Verified the saved changes.")
    finally:
        # Attempt cleanup even if a read or update failed.
        delete_bank(bank_id)

    # Only this lookup expects a missing record.
    try:
        get_bank(bank_id)
    except requests.HTTPError as error:
        if error.response.status_code != 404:
            raise
        if error.response.json() != {"errors": {"id": "Bank not found."}}:
            raise RuntimeError("Unexpected missing bank response.") from error
    else:
        raise RuntimeError("The deleted bank is still available.")
    print("Verified deletion. All CRUD checks passed.")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, RuntimeError) as error:
        raise SystemExit(f"API check failed: {error}") from error
