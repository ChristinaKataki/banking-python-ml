# Project architecture

The bank app and the loan study run independently. This is the initial design.
We'll add files as the [tickets](BACKLOG.md) need them.

## Planned layout

```text
bank_app/
├── app.py             Flask entry point, page and API routes, shared validation
├── database.py        SQL Server connections and bank queries
├── schema.sql         Database and table setup
├── templates/         Jinja HTML pages and forms, styled with Bootstrap
├── api_client.py      Standalone Python client using Requests
├── requirements.txt   Python dependencies for the bank app
└── tests/             Pytest tests for pages and API responses
machine_learning/      Loan data preparation, model comparison and report
```

## Follow a request to list banks

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as Flask (app.py)
    participant D as database.py
    participant S as SQL Server
    B->>F: GET /banks
    F->>D: get_all_banks()
    D->>S: SELECT id, name, location FROM banks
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

## Where decisions belong

- **HTTP and input.** Start in `app.py` so both routes are easy to find.
  For writes, extract fields from the form or JSON and pass them to the
  same validation function. Each route formats errors for its own caller.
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
