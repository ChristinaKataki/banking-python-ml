"""Prepare the same training and test rows for both loan models."""

from sklearn.model_selection import train_test_split

from loan_data import INPUTS, TARGET, load_loans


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


if __name__ == "__main__":
    train, test = prepare_data()
    print(f"Training: {len(train):,} applications, {train[TARGET].mean():.1%} approved")
    print(f"Testing:  {len(test):,} applications, {test[TARGET].mean():.1%} approved")
