"""Prepare the same training and test rows for both loan models."""

import pandas as pd
from sklearn.model_selection import train_test_split

from loan_data import DATA_FILE, INPUTS, TARGET, load_loans


def prepare_data():
    loans = load_loans()[INPUTS + [TARGET]].copy()

    # Fixed definitions use no statistics from the test set.
    loans["self_employed"] = loans["self_employed"].map({"No": 0, "Yes": 1})
    loans[TARGET] = loans[TARGET].map({"Rejected": 0, "Approved": 1})
    if loans.isna().any().any():
        raise ValueError("Check the selected columns for missing values or unknown categories.")

    train, test = train_test_split(
        loans,
        test_size=0.20,
        random_state=42,
        stratify=loans[TARGET],
    )
    return train, test


def export_split(rows, path):
    rows.to_csv(path, index=False, lineterminator="\n")

    # The original row index is not part of the exported dataset.
    saved = pd.read_csv(path)
    if not saved.equals(rows.reset_index(drop=True)):
        raise ValueError(f"Exported data differs from the prepared rows in {path}")


if __name__ == "__main__":
    train, test = prepare_data()
    output_dir = DATA_FILE.parent / "processed"
    output_dir.mkdir(exist_ok=True)
    export_split(train, output_dir / "train.csv")
    export_split(test, output_dir / "test.csv")

    print(f"Training: {len(train):,} applications, {train[TARGET].mean():.1%} approved")
    print(f"Testing:  {len(test):,} applications, {test[TARGET].mean():.1%} approved")
