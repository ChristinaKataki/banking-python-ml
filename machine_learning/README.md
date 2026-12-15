# Loan approval study

The goal is to predict whether a lender approved a mortgage application.

## Dataset

Wooldridge’s [loanapp.csv](data/loanapp.csv) was downloaded from
[Rdatasets](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/cc03c29690889dbe83089f5206e2422db8c3f71f/csv/wooldridge/loanapp.csv). It contains
1,989 mortgage applications. Lenders approved 1,745 and denied 244.
The approvals include 61 offers that applicants declined.

## Inputs and target

The study uses five inputs to predict `approve`. The column names follow the
[Wooldridge data dictionary](https://vincentarelbundock.github.io/Rdatasets/doc/wooldridge/loanapp.html).

| Column | Meaning |
| --- | --- |
| `appinc` | Applicant income in thousands of dollars |
| `loanamt` | Loan amount in thousands of dollars |
| `term` | Loan term in months |
| `self` | 1 if self-employed, 0 otherwise |
| `chist` | 0 if accounts were at least 60 days delinquent, 1 otherwise |
| `approve` | 1 if approved, 0 if denied |

The inputs exclude `action` and `reject` because both reveal the outcome.

## Limitations

The credit history flag records delinquency and provides no numerical credit
score. Historical lending decisions may reflect bias. Predicting approval
does not establish whether the applicant would repay the loan or whether
the decision was fair.

## Original study

W. C. Hunter and M. B. Walker (1996), “The Cultural Affinity Hypothesis and
Mortgage Lending Decisions,” *Journal of Real Estate Finance and Economics*
13, 57–70.

[Rdatasets](https://github.com/vincentarelbundock/Rdatasets#license) lists the
redistribution terms for the data as unconfirmed.
