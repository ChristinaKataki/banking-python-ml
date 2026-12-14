# Flask route tests

From the repository root, compare the registered routes with the tests below.

```sh
python -m flask --app bank_app.app routes
python -m pytest -q bank_app/tests
```

The Flask test client runs requests in process. Mocks stand in for database
calls so the route tests can check responses without a running SQL Server.
The table lists the methods shown by Flask's routes command. Flask also
supplies HEAD and OPTIONS automatically. We specifically check that HEAD
on the deletion page leaves the record untouched.

## JSON and health

| Method | Path | HTTP responses | Test file |
| --- | --- | --- | --- |
| GET | `/health` | 200 | test_app.py |
| GET | `/api/banks` | 200 including empty list | test_read_banks.py |
| POST | `/api/banks` | 201, 400, 415 | test_create_bank.py, test_request_errors.py |
| GET | `/api/banks/<id>` | 200, 400, 404 | test_read_banks.py, test_request_errors.py |
| PUT | `/api/banks/<id>` | 200, 400, 404, 415 | test_update_bank.py, test_request_errors.py |
| DELETE | `/api/banks/<id>` | 204, 400, 404 | test_delete_bank.py, test_request_errors.py |

## Browser

| Method | Path | HTTP responses | Test file |
| --- | --- | --- | --- |
| GET | `/banks` | 200 including empty directory | test_bank_pages.py |
| GET | `/banks/<id>` | 200, 400, 404 | test_bank_pages.py |
| GET | `/banks/new` | 200 | test_bank_forms.py |
| POST | `/banks/new` | 303, 400 | test_bank_forms.py |
| GET | `/banks/<id>/edit` | 200, 400, 404 | test_bank_forms.py |
| POST | `/banks/<id>/edit` | 303, 400, 404 | test_bank_forms.py |
| GET | `/banks/<id>/delete` | 200, 400, 404 | test_delete_page.py |
| POST | `/banks/<id>/delete` | 200 without confirmation, 303 after deletion, 400, 404 | test_delete_page.py |
| GET | `/static/banks.css` | 200 | test_app.py |
