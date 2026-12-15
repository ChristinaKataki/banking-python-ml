# Loan approval study

We want to predict whether a lender approved a mortgage application. Wooldridge’s
`loanapp` dataset records actual lending decisions for 1,989 applications.
Of these, 1,745 were approved and 244 were denied. Approvals include 61 offers
that applicants chose not to accept.

## Data file

[loanapp.csv](data/loanapp.csv) is included in the repository and works offline.
It matches the [original CSV from Rdatasets](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/cc03c29690889dbe83089f5206e2422db8c3f71f/csv/wooldridge/loanapp.csv).
Keep the file unchanged so we can revisit our choice of inputs later.

[Rdatasets](https://github.com/vincentarelbundock/Rdatasets#license) could not
confirm the redistribution terms for the data. Check those terms before
publishing the dataset.

## Columns for the study

During preprocessing, select the five inputs below by name and use `approve`
as the target. These inputs describe the applicant’s finances, employment,
credit history and requested loan. See the
[Wooldridge data dictionary](https://vincentarelbundock.github.io/Rdatasets/doc/wooldridge/loanapp.html).

| Column | Meaning |
| --- | --- |
| `appinc` | Applicant income in thousands of dollars |
| `loanamt` | Loan amount in thousands of dollars |
| `term` | Loan term in months |
| `self` | 1 if self-employed, 0 otherwise |
| `chist` | 0 if accounts were at least 60 days delinquent, 1 otherwise |
| `approve` | 1 if approved, 0 if denied |

We exclude `action` and `reject` because both reveal the lender’s decision.
Using either as an input would give the model the answer during training.

The credit history flag is a rough measure and provides no numerical credit
score. Historical lending decisions can reflect bias. This study cannot tell
us whether an applicant would repay a loan or whether a decision was fair.

## Original study

W. C. Hunter and M. B. Walker (1996), “The Cultural Affinity Hypothesis and
Mortgage Lending Decisions,” *Journal of Real Estate Finance and Economics*
13, 57–70.
