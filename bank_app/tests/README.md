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

## Optional browser and SQL Server workflow

This test writes and deletes real records. It uses Chromium, Requests
and a running Flask server. Its filename, `workflow.py`, keeps it out
of the default pytest run so unit tests still work without those services.

1. Use a disposable SQL Server instance. For Docker, free port 1433
   and follow the [database setup](../../README.md#start-sql-server-for-development)
   with a fresh project name, for example
   `docker compose -p bank-workflow up -d`. Wait for initialization and
   create the application login as described in the README.
2. Check that the Flask database settings point to this test instance.
   The test stops before writing if the API list contains any rows.
   An empty list alone cannot identify the intended database.
3. From the repository root with the virtual environment active, run
   `python -m flask --app bank_app.app run --port 5017`.
4. In a second terminal, activate the same environment and run the
   commands below. Playwright is only needed for this test. If Chromium
   is already on PATH as `chromium`, skip the browser installation.

```sh
python -m pip install playwright
python -m playwright install chromium
python -m pytest -q bank_app/tests/workflow.py
```

The test creates a bank through each interface, checks edits in both
directions and verifies that a rejected edit leaves both rows intact.
It cancels a deletion, confirms it, then checks that saving an open
edit form cannot recreate a bank deleted through the API.

A passing run leaves the table empty. A failed run may leave test rows
for inspection. Stop Flask and run `docker compose -p bank-workflow down`
if you used the example project. Docker keeps the volume for reuse.
