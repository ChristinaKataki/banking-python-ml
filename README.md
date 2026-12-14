# Validata

We'll build a bank management app and compare two models for predicting loan approval, as outlined in the [project brief](Validata%20Group_Python_ML%20Task%20%282%29.pdf).

See the [planned layout and request flow](ARCHITECTURE.md).

## Bank app development setup

Developed and tested with Python 3.12.

From the repository root, create a virtual environment once
to keep this project's packages separate from other Python projects.

```sh
python -m venv .venv
```

Activate it whenever you open a new terminal.

- macOS or Linux (Bash or Zsh) — `source .venv/bin/activate`
- Windows (PowerShell) — `.\.venv\Scripts\Activate.ps1`

Install the dependencies and check the setup.

```sh
python -m pip install -r bank_app/requirements.txt
python -m pip check
python -m pytest -q bank_app/tests
```

The setup tests check that the SQL Server driver loads and that Flask can
read JSON prepared by Requests. They run without a database or web server.
See the [route test map](bank_app/tests/README.md) to find tests by URL and HTTP method.
For a live check, follow the [optional browser and SQL Server workflow](bank_app/tests/README.md#optional-browser-and-sql-server-workflow).

## Start Flask locally

From the repository root with the virtual environment active, run

```sh
python -m flask --app bank_app.app run
```

Open `http://127.0.0.1:5000/health` in your browser. You should see
`{"status":"ok"}`. This checks that Flask can respond even when SQL Server
is offline. Press Ctrl+C in the terminal to stop the development server.

## Start SQL Server for development

Use Docker Compose v2 with Linux containers on an x86-64 host. Allow at
least 2 GB of memory for SQL Server and keep local port 1433 free.
The Compose file starts SQL Server 2022 Developer Edition for development
and testing. Starting it accepts [Microsoft's license terms](https://aka.ms/useterms).

1. Copy [.env.example](.env.example) to `.env` in the repository root.
2. Set `MSSQL_SA_PASSWORD` in `.env` to a unique password. Use at least
   12 characters with uppercase and lowercase letters, digits and symbols.
   Single-quote the value to keep characters like `$` literal. Keep this
   administrator password local. Git ignores `.env`.
3. From the repository root, run the following commands.

```sh
docker compose up -d
docker compose ps -a
```

Wait for `sqlserver` to show **healthy** and `init` to show **Exited (0)**.
The initializer waits for a successful SQL query, then runs
[bank_app/schema.sql](bank_app/schema.sql) once and exits. Check
`docker compose logs init sqlserver` if startup fails.

On Linux, if the initializer reports access denied opening `/schema.sql`
(error `0x80070005`), the checkout may restrict reads to the file owner.
The container runs as a separate user. Run `chmod a+r bank_app/schema.sql`
and retry `docker compose up -d`. Keep `.env` private.

Connect to `127.0.0.1,1433` and select `bank_management`. The local setup
uses `sqlcmd -C` to trust the development server's self-signed certificate.
To rerun initialization while the server is healthy, use
`docker compose run --rm init`. The script creates missing objects and leaves
existing tables and rows alone. It does not migrate older schemas.

Run `docker compose down` to stop the services. The named volume retains
the data and the original administrator password. Editing `.env` alone
won't change that password.

### Using an existing SQL Server

Open `bank_app/schema.sql` in SQL Server Management Studio and execute the
whole file, or run `sqlcmd -S SERVER -U LOGIN -b -i bank_app/schema.sql`
with your own server and login. Use an account with permission to create
the database if missing and create tables in it. The script uses `GO` to
separate batches.

### Check that setup preserves rows

On a disposable development instance, run the following query after setup.
Record the returned ID. Run setup again, then repeat just the SELECT.
The same row and ID should still be present exactly once.

```sql
INSERT INTO bank_management.dbo.banks (name, location)
VALUES (N'Setup test', N'Αθήνα');

SELECT id, name, location FROM bank_management.dbo.banks
WHERE name = N'Setup test';
```

## Connect Python to SQL Server

After initialization, use a separate login for the app. If you already have
a login with read and write access to `dbo.banks`, skip the SQL below.

For local development, connect as an administrator in SQL Server Management
Studio. Replace the placeholder with a unique strong password and run this
once per database volume. Keep the password out of saved scripts.

```sql
USE master;
GO
CREATE LOGIN bank_app WITH PASSWORD = '<replace before running>';
GO
USE bank_management;
GO
CREATE USER bank_app FOR LOGIN bank_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON dbo.banks TO bank_app;
GO
```

Copy the five `DB_*` entries from [.env.example](.env.example) into your
local `.env` if missing. Set `DB_PASSWORD` to the app login's password.
The sample host, port, database and username match the local setup above.
Shell variables override values in the file.

With the virtual environment active and dependencies installed, run this
from the repository root.

```sh
python -m bank_app.database
```

An empty table prints `Connected. Bank count: 0`. The command only reads
the table. The `with` block closes the connection even if the query fails.

## Create a bank

With SQL Server initialized, the app login configured and Flask running,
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
