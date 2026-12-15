"""Shared column definitions and CSV loading for the loan study."""

from pathlib import Path

import pandas as pd


DATA_FILE = Path(__file__).parent / "data" / "loan_approval_dataset.csv"
INPUTS = ["income_annum", "loan_amount", "loan_term", "cibil_score", "self_employed"]
TARGET = "loan_status"


def load_loans():
    return pd.read_csv(DATA_FILE, skipinitialspace=True)
