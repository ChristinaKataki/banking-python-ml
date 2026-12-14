# Bank management app

Manage banks through a Flask web interface, a JSON API or a Python client.
They share a Microsoft SQL Server database. The loan study in the
[project brief](Validata%20Group_Python_ML%20Task%20%282%29.pdf) is a separate task.

[Architecture](ARCHITECTURE.md) · [Route tests](bank_app/tests/README.md) · [API examples](#create-a-bank)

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

### 2. Configure local credentials

Copy [.env.example](.env.example) to `.env` in the repository root.
Use `Copy-Item .env.example .env` in PowerShell or `cp .env.example .env`
in Bash. If you have a local file already, edit it in place. Git ignores it.

For Docker, leave the host, port, database and username at their defaults.
Set two different passwords now. You will use them in step 4.

| Variable | Purpose |
| --- | --- |
| `MSSQL_SA_PASSWORD` | Docker's SQL Server administrator (`sa`) |
| `DB_PASSWORD` | Flask's limited SQL login (`bank_app`) |

Choose unique passwords of at least 12 characters with uppercase and
lowercase letters, digits and symbols. For this walkthrough avoid single
quotes and dollar signs to simplify pasting into SQL. Enclose each value
in single quotes in `.env`. Shell variables override the file.

### 3. Initialize SQL Server

Choose **one** option.

#### Option A — Docker

Start Docker with Linux containers on an x86-64 host. Reserve at least
2 GB of memory for SQL Server and keep port 1433 free. Starting the
SQL Server 2022 Developer container accepts
[Microsoft's license terms](https://aka.ms/useterms).

```sh
docker compose up -d
docker compose ps -a
```

Repeat the second command until `sqlserver` is **healthy** and `init`
shows **Exited (0)**. This is normal. The initializer runs
[bank_app/schema.sql](bank_app/schema.sql) to create `bank_management`
and `dbo.banks`, then exits.

If `init` exits with code 1, check `docker compose logs init`.
On Linux, if the initializer cannot read `/schema.sql` (error
`0x80070005`), run `chmod a+r bank_app/schema.sql` and retry
`docker compose up -d`. Keep `.env` private.

#### Option B — Existing SQL Server

Skip Docker and leave `MSSQL_SA_PASSWORD` empty. Execute the entire
[SQL script](bank_app/schema.sql) in SQL Server Management Studio (SSMS)
with permission to create the database and table, or use
`sqlcmd -S SERVER -U LOGIN -b -i bank_app/schema.sql`.
The script creates missing objects and preserves existing rows. It does
not migrate an older schema.

Set `DB_HOST`, `DB_PORT`, `DB_NAME` (normally `bank_management`),
`DB_USER` and `DB_PASSWORD` in `.env` for your server. If this SQL login
already has SELECT, INSERT, UPDATE and DELETE on `dbo.banks`, skip step 4.

### 4. Create the application login once

For Docker, open the SQL prompt inside the running container.

```sh
docker compose exec sqlserver /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -C -b
```

When prompted, enter the **administrator password** without surrounding
quotes. The `-C` flag trusts the local development certificate.
Alternatively, connect using SSMS as an administrator. The Docker server
address in SSMS is `127.0.0.1,1433`.

At the SQL prompt or in an SSMS query window, replace `<replace before running>`
with the **DB_PASSWORD** value, keeping one pair of single quotes.
Run this once for a fresh database. Do not save the filled-in script.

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

In sqlcmd, press Enter after the final `GO`, then type `EXIT` and press
Enter to return to the shell.

### 5. Check the connection and start Flask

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

Press Ctrl+C in the Flask terminal. If using Docker, run `docker compose down`.
The volume retains rows, logins and the original administrator password.
Next time, activate the environment, repeat the Docker startup in step 3
if applicable, then run step 5. Skip login creation.

## Troubleshooting

- If initialization fails, inspect `docker compose logs init sqlserver`.
  Editing `.env` alone cannot reset an existing SQL Server password.
- If the connection check fails, check SQL Server readiness, shell
  overrides and the app login from step 4. Restart Flask after editing
  `.env`.

## API examples

The following examples are optional. Use Bash for the curl commands.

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
