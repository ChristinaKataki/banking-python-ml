# Project architecture

The bank app and the loan study run independently. This is the initial design.
We'll add files as the [tickets](BACKLOG.md) need them.

## Planned layout

```text
bank_app/
├── app.py             Flask entry point, Blueprint registration and health check
├── api.py             JSON endpoints under /api
├── web.py             HTML pages and forms
├── validation.py      URL and JSON parsing, API validation errors
├── schemas.py         Pydantic input validation and response fields
├── database.py        SQL Server connections and bank queries
├── schema.sql         Database and table setup
├── templates/         Jinja HTML pages and forms, styled with Bootstrap
├── api_client.py      Standalone Python client using Requests
├── requirements.txt   Python dependencies for the bank app
└── tests/             Pytest tests for pages and API responses
machine_learning/      Loan data preparation, model comparison and report
```

## Why two Flask Blueprints?

With both forms and JSON endpoints in place, the same operation can
return HTML or JSON. Grouping routes by response type keeps each flow
easy to follow. A Blueprint groups routes for registration on the same
Flask application. Both groups share validation and database functions.

The API Blueprint adds the `/api` prefix once. In templates and redirects,
`url_for("web.bank_page", raw_id=7)` uses the Blueprint name and function
name to build `/banks/7`. The app owns `/health` and static files.

## Follow a request to list banks

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as Flask (web.py)
    participant D as database.py
    participant S as SQL Server
    B->>F: GET /banks
    F->>D: get_all_banks()
    D->>S: SELECT id, name, location FROM dbo.banks ORDER BY id
    S-->>D: Rows
    D-->>F: List of bank records
    F->>F: Render banks.html with Jinja
    F-->>B: HTML page
```

The Python client sends `GET /api/banks`. Flask calls the same
`get_all_banks()` function and returns the records as JSON. Separate routes
let the browser use ordinary HTML forms and the client use REST methods
such as PUT and DELETE. Both routes can use the same Python functions
without making an extra HTTP request inside Flask.

SQL Server does not guarantee row order without an explicit sort. We order
by the unique ID so repeated reads of the same data give the same list.
An empty collection still exists, so clients can always iterate over a
successful list response. A lookup targets one record, so Flask translates
a missing row (`None`) into HTTP 404. Both routes use `BankResponse` to
keep the public fields consistent with the creation response.

## Where decisions belong

- **HTTP and input.** Find JSON handlers in `api.py` and HTML handlers in `web.py`.
  For writes, extract fields from the form or JSON and pass them to the
  same `BankInput` model. Each route formats errors for its own caller.
- **Storage.** Keep SQL in `database.py`. With one table, each operation
  maps naturally to a short query. Pass input values separately as query
  parameters so the driver handles them as data.
- **Business rules.** Listing banks currently takes one query. A service
  would just forward that call. Revisit this when an operation needs to
  coordinate multiple steps or enforce a rule across both interfaces.

For example, suppose a future requirement says every bank edit must also
create an audit record. A shared `update_bank()` service could coordinate
both writes in one transaction so either both succeed or neither does.
We could test that behavior once, independently of HTML and JSON.

### Why pass named fields to the database?

For `POST /api/banks`, Flask validates the request with `BankInput` and calls
`database.create_bank(name=bank.name, location=bank.location)`. The `*` in
the function signature requires callers to name both arguments. Both are
strings, so a positional mix-up could otherwise store a city as a bank name.

Passing the whole input model would save some repetition. With just two
fields, spelling them out keeps the SQL code independent of Pydantic.
The database returns the saved row as a dictionary. Flask uses
`BankResponse` to select the public fields, so adding a database column
won't accidentally expose it through the API.

Revisit a shared model if several operations start passing the same long
list of fields or if a bank gains business rules of its own.

### Why require both fields for updates?

The bank has only two editable fields. Replacing both with PUT lets creation
and updates share `BankInput` and avoids special rules for omitted fields.
The URL identifies the bank. SQL uses that ID only in the WHERE clause.

SQL Server's `OUTPUT INSERTED` returns the values after the update in the
same statement. If no row matches, `fetchone()` returns `None` and Flask
responds with 404. This saves a separate lookup.

### How does DELETE detect a missing bank?

The primary key limits the deletion to one row. SQL Server's
`OUTPUT DELETED.id` returns the ID only when the statement removes a row.
This lets Flask return 204 for a deletion or 404 for a missing ID
without a separate existence check.

Repeating the request leaves the database in the same state even though
the status changes from 204 to 404. This is what makes DELETE idempotent.

## Bank table

The `bank_management` database will store banks in `dbo.banks`. SQL Server
assigns the ID. Users supply both the name and the location.

| Column | SQL Server definition | Purpose |
| --- | --- | --- |
| `id` | `INT IDENTITY(1,1) PRIMARY KEY` | A unique, stable identifier that stays the same when a bank is renamed. |
| `name` | `NVARCHAR(150) NOT NULL` | A required bank name, including names written in Greek or other scripts. |
| `location` | `NVARCHAR(255) NOT NULL` | A required location with room for a city or a longer address. |

Python will reject blank input and explain which field needs attention.
Because `NOT NULL` still allows empty strings, SQL Server will also enforce
`CHECK (LEN(name) > 0)` and `CHECK (LEN(location) > 0)`. SQL Server's
`LEN` ignores trailing spaces, so these checks reject empty or space-only
values. Python will also catch other whitespace such as tabs.

Only the ID must be unique. Two branches of the same bank could share a
name and city, and the brief gives no rule for treating them as duplicates.

### Why use an integer instead of a UUID?

One SQL Server database assigns every ID, so a sequence starting at 1
with an increment of 1 is enough. An `INT` uses 4 bytes and makes a URL
like `/api/banks/42` easy to read. Sequential IDs are easy to guess, so
knowing an ID should never count as permission to access a record.

A UUID lets independent systems create IDs without coordinating, which
would help if branches created records offline and synchronized them later.
SQL Server stores a UUID as a 16-byte `UNIQUEIDENTIFIER`. That makes index
keys larger, and random UUIDs can cause more page splits when used as a
clustered key. Revisit this choice if we need independent ID generation.

## How does the API distinguish invalid and missing IDs?

Flask passes the ID as text so the routes can return a JSON field error
for values like `abc`. The default integer route would reject that URL
before our code runs and Flask would send an HTML error page.

GET, PUT and DELETE share `parse_bank_id`. It checks the positive SQL
Server INT range before opening a connection. An invalid ID gets 400.
For a valid ID, the database operation tells us whether the bank exists.
A missing row gets 404.

Both request parsers in `validation.py` return a value and an error.
On success the error is `None`. On failure the route returns the error
immediately, before calling the database.

A bank ID is one number, so Pydantic's `TypeAdapter` can validate it
directly. We check for ASCII digits first because Pydantic accepts
strings like `1.0` as integers. The adapter then converts the text and
checks the SQL Server range. JSON bodies still use the `BankInput` model
because they have multiple named fields.

## Browser pages

Flask renders `banks.html` for the directory and `bank.html` for a single
bank. Both extend `base.html` for the shared header and styles. Jinja
escapes saved text by default. Links use the bank ID because two banks
can have the same name. The detail page links to the edit form.

## Adding and editing banks

Separate Flask functions keep each workflow easy to follow. Only
`edit_bank` needs to validate an ID and handle a missing record.
Each function handles GET and POST together so the code that displays
a form sits beside the code that processes it.

Both pages use `bank_form.html` because they collect the same fields.
GET opens an empty form at `/banks/new` or loads the current bank at
`/banks/<id>/edit`. POST submits to the same URL. The URL determines
which bank to update, so the form needs no hidden ID.

The form and JSON API both call `validate_bank` in `validation.py`.
If validation fails, Flask renders the original form values alongside
the errors. Only validated values reach the database. After saving,
HTTP 303 directs the browser to GET the bank details. Refreshing that
page repeats the read and avoids a second submission.

## Confirming deletion in the browser

GET `/banks/<id>/delete` displays the name, location and ID so users can
distinguish banks with the same name. Cancel links back to the details
without submitting the form. This works without JavaScript.

HTML forms support POST for writes. Only a POST carrying the delete
button's confirmation value calls `database.delete_bank`. If the bank
has already disappeared, the page returns 404. After a successful
deletion, a 303 redirect takes the browser to the directory so refreshing
repeats only the GET. The API continues to use HTTP DELETE.

## Standalone Python client

`bank_app/api_client.py` runs in a separate process and uses Requests
to reach Flask over HTTP. It needs no database credentials. Each call
checks the expected status and body, including a second read to verify
the update persisted and a final 404 to verify deletion.

Each endpoint has a Python function so callers can choose individual
operations. The private `_send` helper handles timeouts and HTTP status
checks. Only `main()` runs the demonstration, prints progress and treats
a 404 after deletion as expected.

Names can repeat, so the demo uses the ID from the validated creation
response. Once it has that ID, a `finally` block attempts deletion even
if a read or update fails. If creation returns an unexpected response,
the client stops because it cannot reliably identify its test bank.

## Local SQL Server setup

`docker compose run --rm init` starts SQL Server and runs `schema.sql`.
Only the short-lived SQL client runs as container root to read the
read-only schema mount on restrictive Linux checkouts.

The tracked `.env` holds only public demo settings. Compose passes
`DB_PASSWORD` to SQL Server and the initializer. Python loads the same
file with python-dotenv so the Flask server and standalone connection
check both work. Existing shell variables take precedence.

For this local exercise, Flask uses SQL Server's built-in `sa` login.
This removes the extra login script and a second password. The cost is
full administrator access across the instance. Anyone who can reach
SQL Server can use the published password. Keep the port bound to
localhost and use only sample data on a trusted machine.

On a shared server, use a dedicated account with SELECT, INSERT, UPDATE
and DELETE on the banks table. Supply its credentials through the shell.
