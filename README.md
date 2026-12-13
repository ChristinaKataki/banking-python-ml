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
