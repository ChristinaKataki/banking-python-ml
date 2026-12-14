from unittest.mock import Mock, patch

import pytest

from bank_app import api_client


def response(status, body=None):
    result = Mock(status_code=status, content=b"")
    result.json.return_value = body
    return result


created = {"id": 42, "name": "API Test Bank", "location": "Athens"}
updated = {"id": 42, "name": "Updated Test Bank", "location": "Patras"}


@patch("bank_app.api_client.requests.request")
def test_client_follows_created_id(request):
    request.side_effect = [
        response(201, created),
        response(200, created),
        response(200, updated),
        response(200, updated),
        response(204),
        response(404, {"errors": {"id": "Bank not found."}}),
    ]
    api_client.main()

    url = f"{api_client.BANKS_URL}/42"
    assert [call.args for call in request.call_args_list] == [
        ("POST", api_client.BANKS_URL),
        ("GET", url),
        ("PUT", url),
        ("GET", url),
        ("DELETE", url),
        ("GET", url),
    ]


@pytest.mark.parametrize("status, body", [(500, created), (201, {}), (201, {"id": 1})])
@patch("bank_app.api_client.requests.request")
def test_unexpected_creation_stops_before_other_requests(request, status, body):
    request.return_value = response(status, body)
    with pytest.raises(RuntimeError):
        api_client.main()
    request.assert_called_once()


@patch("bank_app.api_client.requests.request")
def test_failed_update_check_still_removes_test_bank(request):
    request.side_effect = [
        response(201, created),
        response(200, created),
        response(200, updated),
        response(200, created),
        response(204),
    ]
    with pytest.raises(RuntimeError, match="did not persist"):
        api_client.main()
    assert request.call_args.args == ("DELETE", f"{api_client.BANKS_URL}/42")
