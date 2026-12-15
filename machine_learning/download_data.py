"""Download the six Wooldridge loanapp columns used in the loan study."""

import csv
from io import StringIO
from pathlib import Path
from urllib.request import urlopen


# Pin the source revision so later edits cannot silently change the sample.
SOURCE = (
    "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/"
    "cc03c29690889dbe83089f5206e2422db8c3f71f/csv/wooldridge/loanapp.csv"
)
OUTPUT = Path(__file__).parent / "data" / "loan_applications.csv"
INPUTS = ["appinc", "loanamt", "term", "self", "chist"]
TARGET = "approve"


def main():
    with urlopen(SOURCE, timeout=30) as response:
        rows = list(csv.DictReader(StringIO(response.read().decode("utf-8"))))

    # Check the sample before replacing a previous download.
    if len(rows) != 1989 or {row[TARGET] for row in rows} != {"0", "1"}:
        raise ValueError("Unexpected loanapp sample size or approval labels.")

    # Select explicitly because action and reject also reveal the decision.
    columns = INPUTS + [TARGET]
    selected = [[row[column] for column in columns] for row in rows]
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(selected)

    print(f"Saved {len(rows)} applications to {OUTPUT}")


if __name__ == "__main__":
    main()
