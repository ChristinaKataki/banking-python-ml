# Predicting loan approval

Each row in [loan_applications.csv](loan_applications.csv) represents one
fictional application. The question is whether the bank approved it.
We have no information about repayment.

## What the columns mean

| Column | Meaning | Values in the simulation |
| --- | --- | --- |
| `income` | Annual applicant income | 20,000 to 120,000 in steps of 1,000 |
| `credit_score` | Fictional credit rating, higher is better | Integers from 450 to 850 |
| `loan_amount` | Principal requested | 2,000 to 50,000 in steps of 500 |
| `loan_term` | Repayment period in months | 12, 24, 36, 48 or 60 |
| `employment_status` | Applicant's work arrangement | employed or self-employed |
| `loan_approved` | Decision to predict | 1 means approved, 0 means rejected |

The first five columns are model inputs. Keep the decision separate.
Income and principal use the same unspecified currency. We assume annual
income and monthly terms because the brief gives no explicit units.

## How we created the data

Part 2 of the [brief](../Validata%20Group_Python_ML%20Task%20%282%29.pdf)
allows expanding its example. We kept the three sample rows unchanged
and generated 997 more. This gives both models the same five inputs
without requiring a download or access to applicant records.

[generate_data.py](generate_data.py) samples each input independently
and uniformly from the values above. It divides the principal by the
term to estimate a monthly payment, ignoring interest. It then divides
that payment by monthly income.

A credit score of 650 and a payment of 20% of monthly income give a 50%
approval probability. A higher credit score raises the probability.
A larger payment share lowers it. The script converts the combined score
to a probability with a logistic function and draws a random decision.
Employment status has no effect on generated decisions by design.
The original three decisions come directly from the brief.

The thresholds and weights are invented. The study can compare how
well models learn this simulation. It cannot establish real bank policy,
fairness or readiness for deployment.

## Reproduce the CSV

The raw CSV is included. To overwrite it with the same sample, run
this command from the repository root using Python 3.12.

```sh
python machine_learning/generate_data.py
```

The generator uses only the Python standard library. The fixed seed
(42) repeats the same random choices on each run.
