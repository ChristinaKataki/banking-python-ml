# Loan approval study

The goal is to predict whether a loan application will be approved.

## Dataset

[loan_approval_dataset.csv](data/loan_approval_dataset.csv) was downloaded from
Archit Sharma’s [Loan Approval Prediction Dataset on Kaggle](https://www.kaggle.com/datasets/architsharma01/loan-approval-prediction-dataset).
It contains 4,269 applications across 13 columns. Of these applications,
2,656 were approved and 1,613 were rejected.

## Inputs and target

The study uses five inputs to predict `loan_status`. The positive class is
`Approved` and the negative class is `Rejected`.

| Input | Meaning |
| --- | --- |
| `income_annum` | Applicant’s annual income |
| `loan_amount` | Requested loan amount |
| `loan_term` | Loan duration |
| `cibil_score` | Applicant’s credit score, ranging from 300 to 900 |
| `self_employed` | Whether the applicant is self-employed (`Yes` or `No`) |

A value of `No` for `self_employed` does not distinguish salaried applicants
from unemployed applicants.

## Reading the CSV

Some column names and text values have leading spaces. Use
`skipinitialspace=True` when reading the CSV with pandas or Python’s
`csv` module.
