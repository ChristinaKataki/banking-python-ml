# Loan approval study

We want to predict whether a lender approved a mortgage application. Wooldridge’s
`loanapp` dataset records actual lending decisions for 1,989 applications.
Of these, 1,745 were approved and 244 were denied. Approvals include 61 offers
that applicants chose not to accept.

## Get the data

From the repository root, run the following command with Python 3.12 and an
internet connection. No sign-in, extra packages or database setup is needed.

```sh
python machine_learning/download_data.py
```

The script downloads a [fixed version of the CSV](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/cc03c29690889dbe83089f5206e2422db8c3f71f/csv/wooldridge/loanapp.csv)
from Rdatasets. Each run replaces the local file
`machine_learning/data/loan_applications.csv`. Git ignores this file.

## What we keep

The first five columns describe the application. The last column is the outcome
we want to predict. We keep the original names so you can look them up in the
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
