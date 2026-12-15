"""Summarize the loan applications without changing the source CSV."""

from loan_data import INPUTS, load_loans


def main():
    loans = load_loans()
    print(f"Applications: {len(loans):,}")
    print(f"Missing values: {loans.isna().sum().sum()}")
    print(f"Repeated IDs: {loans['loan_id'].duplicated().sum()}")

    # Different IDs can hide otherwise identical applications.
    details = loans.drop(columns="loan_id")
    print(f"Duplicate rows ignoring ID: {details.duplicated().sum()}")
    print(f"Repeated combinations of model inputs: {loans.duplicated(INPUTS).sum()}")

    print("\nNumeric ranges")
    numbers = loans.select_dtypes(include="number")
    print(numbers.agg(["min", "max"]).T)
    print(f"Negative residential asset values: {(loans['residential_assets_value'] < 0).sum()}")

    print("\nSelf-employment values:", loans["self_employed"].unique().tolist())
    print("\nLoan decisions")
    for status, count in loans["loan_status"].value_counts().items():
        print(f"{status}: {count:,} ({count / len(loans):.1%})")


if __name__ == "__main__":
    main()
