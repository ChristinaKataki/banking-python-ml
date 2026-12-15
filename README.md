# Bank management app

Manage banks through a Flask web interface, a JSON API or a Python client.
They share a Microsoft SQL Server database. The [loan study](machine_learning/README.md) in the
[project brief](Validata%20Group_Python_ML%20Task%20%282%29.pdf) is a separate task.

[Submission checklist](SUBMISSION.md) · [Architecture](ARCHITECTURE.md) · [Route tests](bank_app/tests/README.md) · [API examples](#create-a-bank)

## Run locally

Use Python 3.12 and either Docker Compose v2 or an existing SQL Server.
Run commands from the repository root, the folder containing `compose.yaml`.
Keep port 5000 free for Flask. This guide uses the local development server.
Keep it on localhost because the app has no authentication.

### 1. Install dependencies and run the tests

Create the virtual environment once. Activate it again whenever you open
a terminal.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux or macOS**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

**All platforms**

```sh
python -m pip install -r bank_app/requirements.txt
python -m pip check
python -m pytest -q bank_app/tests
```

The [pinned packages](bank_app/requirements.txt) include the database driver
and pytest. The unit tests run without SQL Server or Flask running.

### 2. Start the local database

Start Docker with Linux containers on an x86-64 host. Reserve at least
2 GB of memory for SQL Server and keep port 1433 free. Starting the
SQL Server 2022 Developer container accepts
[Microsoft's license terms](https://aka.ms/useterms).

```sh
docker compose run --rm init
```

This starts SQL Server and runs [schema.sql](bank_app/schema.sql) to
create the database and table. Wait for the command to finish. SQL Server
stays running. You can repeat this command without losing saved banks.
Docker Compose and Python read the committed [.env](.env) automatically.
No file copying, manual login creation or SQL editor is needed.

**Local development only.** Flask uses the built-in `sa` login with a
public development password and full control of this SQL Server instance.
Use sample data on a trusted machine. The database port is bound to
`127.0.0.1`. Never reuse this password on a shared or deployed server.

If you created a private `.env` on an older branch, move it outside the
repository **before switching branches**. Git can overwrite ignored files
when checking out a tracked file. Never put real credentials in this
tracked file.

If switching from the previous setup, stop the old Flask process and run
`docker compose down` before starting. Use a fresh terminal to avoid old
shell settings. The new `local_sql_data` volume starts empty. Docker keeps
the previous `sqlserver_data` volume separately. No rows are migrated.

### 3. Check the connection and start Flask

```sh
python -m bank_app.database
```

Expect `Connected. Bank count: 0` on a fresh database. Once that succeeds,
start Flask and leave this terminal running.

```sh
python -m flask --app bank_app.app run
```

Open **[the bank directory](http://127.0.0.1:5000/banks)**. The root URL
`/` has no page. [Health](http://127.0.0.1:5000/health) checks Flask only.
[The JSON list](http://127.0.0.1:5000/api/banks) should show `[]` initially.

## Browse saved banks

With Flask and SQL Server running, open http://127.0.0.1:5000/banks.
Select **Add bank**. Enter a name and submit with a blank location.
Check that the name stays in the form and the location error appears.
Fill in the location and save. Refresh the detail page and confirm the
directory shows only one new entry.

Select **Edit bank** on the detail page. Change the location and select
**Cancel** to discard it. Repeat with **Save changes** and confirm the
location changes while the ID stays the same.

Bootstrap styling loads from jsDelivr and requires internet access.

### Check browser deletion

Create two test banks with the same name and different locations. Open
one and select **Delete bank**. Check the ID and location, then select
**Cancel**. Both banks should still appear in the directory.

Repeat and confirm with the red **Delete bank** button. This permanently
deletes the selected record. Refresh the directory and verify that the
other bank is still there.

## Run the Python API client

Start SQL Server and Flask locally using the steps above. In a second
terminal, activate the same virtual environment and run this command
from the repository root.

```bash
python bank_app/api_client.py
```

The demo sends seven HTTP requests to `http://127.0.0.1:5000/api/banks`.
It creates a test bank, checks the list, reads it, updates it, reads it again, deletes
it and checks that the deleted ID returns 404. That final 404 is expected.
A successful run ends with `All CRUD checks passed.`

The demo writes real data to the local development database. It targets
only the ID returned by creation. If the server stops during the run,
the script exits with an error and a test row may remain. Check the ID
printed at creation before removing any leftover test record.

### Import the client

With Flask running, try this read-only example in Python from the repository root.

```python
from bank_app.api_client import get_banks, get_bank

banks = get_banks()
if banks:
    print(get_bank(banks[0]["id"]))
```

Importing the module sends no requests. The functions return decoded JSON
without printing. `create_bank(name, location)` and
`update_bank(bank_id, name, location)` return the saved bank.
`delete_bank(bank_id)` returns `None` on success. HTTP 4xx and 5xx responses
raise `requests.HTTPError`. Inspect `error.response` for the status and body.

## Stop and restart

Press Ctrl+C in the Flask terminal and run `docker compose down`.
The named volume retains your banks. Next time, activate your Python
environment and repeat steps 2 and 3.

If startup fails, check `docker compose logs sqlserver` and ensure port
1433 is free. If the Python check fails, check for old `DB_*` shell
variables. They override the local defaults.

## Using an existing SQL Server instead of Docker

Skip step 2. Run [schema.sql](bank_app/schema.sql) in SQL Server Management
Studio with permission to create the database and table. Use your own SQL
login with SELECT, INSERT, UPDATE and DELETE access to `bank_management.dbo.banks`.

Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` and `DB_PASSWORD` in the
shell that starts Flask, then continue with step 3. Override all five settings.
Any omitted variable retains its local demo value, including the `sa`
login. Use a separate terminal for local Docker commands so they never
pick up your external database password.

## API examples

The following examples are optional. Use Bash for the curl commands.

## Create a bank

With SQL Server initialized and Flask running,
open a second terminal, activate the virtual environment and start
`python`. Paste this example into the Python prompt.

```python
import requests

response = requests.post(
    "http://127.0.0.1:5000/api/banks",
    json={"name": "Example Bank", "location": "Athens"},
    timeout=10,
)
print(response.status_code, response.json())
```

A successful `POST /api/banks` returns HTTP 201 and the saved bank.
SQL Server assigns the ID, so repeating the request creates a second row.

```json
{"id": 1, "name": "Example Bank", "location": "Athens"}
```

Both fields must be non-empty strings after trimming. Invalid JSON or
invalid fields return HTTP 400. Use `Content-Type: application/json`
to avoid HTTP 415. Requests sets this header when you use `json=`.

Send only `name` and `location`. The API rejects extra fields, including
`id`. A blank name and a numeric location return both errors in one response.

```json
{
  "errors": {
    "name": "String should have at least 1 character",
    "location": "Input should be a valid string"
  }
}
```

For malformed JSON, a non-object body or an unsupported content type,
look for the message under `errors.body`.

## Read banks

With Flask and SQL Server running, open `http://127.0.0.1:5000/api/banks`
in a browser. To retrieve one bank, append its ID from the creation response.

| Request | HTTP status | JSON response |
| --- | --- | --- |
| `GET /api/banks` | 200 | All banks in ascending ID order, or `[]` when empty |
| `GET /api/banks/1` | 200 | The bank with ID 1, including its name and location |
| `GET /api/banks/1` when ID 1 is missing | 404 | `{"errors":{"id":"Bank not found."}}` |

## Update a bank

Replace `1` with the ID returned when you created the bank. Send both
fields, even if you only want to change one. Keep the ID in the URL.

```bash
curl -i -X PUT http://127.0.0.1:5000/api/banks/1 \
  -H 'Content-Type: application/json' \
  -d '{"name":"City Bank","location":"Athens"}'
curl http://127.0.0.1:5000/api/banks/1
```

The PUT returns HTTP 200 and the updated bank. Check that the GET returns
the same ID and both new values. A missing bank returns 404. The same
validation rules and errors apply as for creation.

## Delete a bank

Create two test banks locally. Replace `1` below with the ID of the test
bank you want to permanently delete.

```bash
curl -i -X DELETE http://127.0.0.1:5000/api/banks/1
curl -i http://127.0.0.1:5000/api/banks/1
curl http://127.0.0.1:5000/api/banks
```

Expect HTTP 204 with an empty body, then 404 for the deleted ID.
Check that the list still contains the other bank. Repeating the DELETE
returns 404 because the bank is already gone.

## Check API errors

Run these requests locally and compare `GET /api/banks` before and after.
The list should stay unchanged.

```bash
curl -i http://127.0.0.1:5000/api/banks/abc
curl -i -X POST http://127.0.0.1:5000/api/banks -H 'Content-Type: application/json' -d '{'
```

Both return HTTP 400. The first explains the allowed ID range under
`errors.id`. The second reports invalid JSON under `errors.body`.
A valid ID with no matching bank returns 404. Blank fields return 400
with a message under each affected field. Sending a POST or PUT with
a non-JSON content type returns 415.
