# Loan approval study

[Both projects](../README.md) · [Read the two-page report](report.pdf) · [LaTeX source](report.tex)

The goal is to predict whether a loan application will be approved.

## Run the study

Use Python 3.12 from the repository root. Start in a fresh virtual environment
and install only the [study dependencies](requirements.txt).

```sh
python -m venv .venv-ml
```

Activate with `source .venv-ml/bin/activate` on Linux or macOS, or
`.\.venv-ml\Scripts\Activate.ps1` in PowerShell. Then run

```sh
python -m pip install -r machine_learning/requirements.txt
python machine_learning/evaluate_models.py
python machine_learning/feature_importance.py
```

Both scripts use the [committed training and test files](data/processed/).
For the full workflow, start with [data inspection](#inspect-the-data)
and [regenerate the split](#prepare-training-and-test-sets).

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

## Inspect the data

Run these commands from the repository root with Python 3.12.

```sh
python -m pip install -r machine_learning/requirements.txt
python machine_learning/inspect_data.py
```

The script ignores spaces after commas when reading the CSV. It leaves the
file unchanged.

### Findings

- All 4,269 rows have complete values and unique application IDs. No rows
  match on every field after excluding the ID. Each combination of the five
  model inputs is also unique.
- Annual income ranges from 200,000 to 9,900,000, loan amounts from 300,000
  to 39,500,000 and loan terms from 2 to 20. Credit scores fall within
  300-900. Self-employment has two values, `Yes` and `No`.
- 28 applications report a residential asset value of −100,000. The cause
  is unknown. This field is outside the five model inputs, so all rows
  remain in the study.
- Approvals account for 62.2% of applications and rejections for 37.8%.
  Always predicting approval would reach 62.2% accuracy on this dataset
  while missing every rejection.

## Prepare training and test sets

The preprocessed dataset consists of [train.csv](data/processed/train.csv)
and [test.csv](data/processed/test.csv). Each file contains the five inputs
followed by the encoded decision, `loan_status`.

To regenerate both files, run `python machine_learning/prepare_data.py` from
the repository root after installing the requirements above. The script
overwrites both CSVs and reads each one back to verify the columns, row
order and values against the prepared data.

| Set | Applications | Approved | Rejected |
| --- | ---: | ---: | ---: |
| Training (80%) | 3,415 | 2,125 | 1,290 |
| Test (20%) | 854 | 531 | 323 |

An 80/20 split leaves hundreds of examples of each outcome for evaluation
while keeping more training examples than a 70/30 split. Stratifying by
`loan_status` keeps the approval rate near 62.2% in both sets. The fixed
random seed (42) gives both models the same rows on each run with the
same input order.

The script keeps the five inputs and the target. It maps `Yes` and `Approved`
to 1, and `No` and `Rejected` to 0. These mappings are fixed in advance.
The selected fields are complete, so the script flags missing values or
unexpected categories for review.

Numeric values stay in their original units. KNN needs scaling because it
compares distances. Its training pipeline fits the scaler on each
training fold to keep validation and test data out of that calculation.
The decision tree can use the original units.

## Train K-nearest neighbors (KNN)

Run `python machine_learning/train_knn.py` from the repository root.
The script reads [train.csv](data/processed/train.csv) and prints the mean
validation scores for each candidate and the best k for each metric.

KNN finds the `k` closest training applications by Euclidean distance.
Each gets one vote. For example, if three of five neighbors were approved,
KNN predicts approval. Odd values of `k` avoid tied votes between the two
outcomes.

Income and loan amounts use much larger numbers than loan terms or credit
scores. To keep their units from dominating distance, the pipeline subtracts
each numeric feature’s training mean and divides by its standard deviation.
The binary self-employment flag stays at 0 or 1.

### Choosing k

`GridSearchCV` divides the 3,415 training rows into five folds with similar
approval rates. For each candidate, it fits the scaler and KNN on four folds
and validates on the fifth. Each fold serves as validation once.

| Neighbors | Accuracy | Precision | Recall | Specificity | F1 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 0.9452 | 0.9583 | 0.9534 | 0.9318 | 0.9558 |
| 5 | **0.9529** | **0.9624** | **0.9619** | **0.9380** | **0.9621** |
| 7 | 0.9499 | 0.9609 | 0.9586 | 0.9357 | 0.9597 |
| 9 | 0.9482 | 0.9595 | 0.9572 | 0.9333 | 0.9583 |
| 11 | 0.9482 | 0.9621 | 0.9544 | **0.9380** | 0.9582 |

Accuracy measures the share of all decisions predicted correctly. Precision
measures how many predicted approvals were actual approvals. Recall
(sensitivity) measures how many actual approvals the model identified.

Specificity measures how many actual rejections the model identified.
Setting `pos_label=0` calculates recall for rejections. Both 5 and 11 neighbors
identified 1,210 of 1,290 rejections across the five validation folds.

F1 balances precision and recall for approvals. With `refit="f1"`, the
search selects the highest mean F1 and refits the pipeline with five
neighbors on all 3,415 training rows. The 854 test rows remain reserved
for the final comparison with the decision tree.

## Train the decision tree

Run `python machine_learning/train_tree.py` from the repository root.
A decision tree learns a series of yes/no questions. Each question compares
one feature with a threshold, so the inputs can stay in their original units.

### Choosing a split criterion and depth limit

At each node the tree tries questions such as “Is the CIBIL score at most
549.5?” It chooses the split that most reduces impurity, a measure of how
mixed the decisions are. Each child’s impurity is weighted by its share
of the parent’s applications.

- **Gini** measures the probability that two independent draws from the
  node’s class distribution have different labels.
- **Entropy** measures uncertainty about the label in bits. The reduction
  in entropy from a split is called information gain.

Both measures reach zero when all applications in a node have the same
decision. Either criterion can choose a different threshold because they
give different weights to changes in class proportions.

The depth limit caps the number of questions along a path. Shallow trees
can miss patterns, while deep trees can fit details specific to training
examples. Grid search tests both criteria at every limit from 1 through 30
using the same five training folds as KNN.

#### Best F1 configuration for each criterion

Each row shows the five validation metrics for one configuration, averaged
over the same five folds.

| Criterion | `max_depth` | Accuracy | Precision | Recall | Specificity | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gini | 20 | 0.9818 | 0.9841 | 0.9868 | 0.9736 | **0.9854** |
| Entropy | 15 | 0.9798 | 0.9818 | 0.9859 | 0.9698 | 0.9838 |

Gini achieved the highest mean F1. Every limit from 20 through 30 tied
for that score, so grid search selected the first one, 20. The tree
refitted on all 3,415 training rows reached an actual depth of 16.

#### Best configurations by metric

Each row identifies the settings that maximized that metric independently
across all 60 configurations.

| Metric | Best criterion | Best depth limits | Best mean score |
| --- | --- | --- | ---: |
| Accuracy | Gini | 20-30 | 0.9818 |
| Precision | Both | 1 | 0.9949 |
| Recall | Both | 2 | 0.9991 |
| Specificity | Both | 1 | 0.9922 |
| F1 | Gini | 20-30 | 0.9854 |

Both training scripts use [validation.py](validation.py) to define the
metrics, print the mean scores and list tied winners for each metric.

### Example prediction

The sixth application in [train.csv](data/processed/train.csv) reaches a
decision after just two questions.

1. Is the CIBIL score at most 549.5? Yes, the score is 320.
2. Is the loan term at most 5? No, the term is 16.

This path ends at a leaf where all 1,139 training applications were rejected.
The tree therefore predicts rejection (0). This example illustrates a learned
rule. Performance on unseen applications requires the separate test set.

## Compare the models on held-out applications

Run `python machine_learning/evaluate_models.py` from the repository root.
The script repeats both training searches using only the training data.
It then reads [test.csv](data/processed/test.csv) once and evaluates both
selected models on the same 854 applications.

| Model | Accuracy | Precision | Recall | Specificity | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| KNN (5 neighbors) | 0.9602 | 0.9662 | 0.9699 | 0.9443 | 0.9680 |
| Decision tree (Gini, depth limit 20) | 0.9871 | 0.9869 | 0.9925 | 0.9783 | 0.9897 |

### Confusion matrices

Each row shows how a model classified applications with the same recorded
decision. The test set contains 323 rejections and 531 approvals.

| Model | Recorded decision | Predicted rejection | Predicted approval |
| --- | --- | ---: | ---: |
| KNN | Rejected | 305 | 18 |
| KNN | Approved | 16 | 515 |
| Decision tree | Rejected | 316 | 7 |
| Decision tree | Approved | 4 | 527 |

- A **false positive** means the model predicted approval for a recorded
  rejection. KNN made 18 such errors and the tree made 7.
- A **false negative** means the model predicted rejection for a recorded
  approval. KNN made 16 such errors and the tree made 4.

The tree made 11 errors compared with 34 for KNN and scored higher on all
five metrics on this split. These scores measure agreement with recorded
decisions. The dataset gives no repayment outcomes, so the scores cannot
establish which model would reduce loan defaults.

## Which inputs mattered most?

Run `python machine_learning/feature_importance.py` from the repository root.
Both models relied most on the CIBIL credit score. Shuffling that column
reduced the decision tree’s F1 from 0.9897 to about 0.6465 on average.

The script uses **permutation importance**. It shuffles one column among
the 854 test applications while keeping the other inputs, recorded decisions
and fitted model fixed. It subtracts the resulting F1 from the original F1.
A larger drop indicates greater reliance on that input.

Each cell shows the mean F1 drop ± one standard deviation across 30 shuffles.
Both models use the same shuffles. The spread describes variation across
shuffles on this test set.

| Input | KNN | Decision tree |
| --- | ---: | ---: |
| CIBIL score | 0.3219 ± 0.0123 | 0.3432 ± 0.0131 |
| Loan term | 0.0389 ± 0.0056 | 0.0401 ± 0.0043 |
| Annual income | 0.0219 ± 0.0052 | 0.0398 ± 0.0041 |
| Loan amount | 0.0196 ± 0.0043 | 0.0417 ± 0.0040 |
| Self-employment | 0.0002 ± 0.0030 | 0.0001 ± 0.0007 |

Loan term ranked second for KNN. For the tree, the drops for loan amount,
term and income were close relative to their variation. Shuffling
self-employment barely changed either model’s F1 on average.

Shuffling can create unusual combinations, such as a large loan paired
with a very low income. Related inputs can also carry overlapping information.
These scores describe how the fitted models use this dataset. They cannot
establish why a lender made a decision or whether changing one input would
cause a different outcome.

## Model recommendation

Choose the **Gini decision tree with a depth limit of 20** for a pilot
that predicts recorded approval decisions. Run it alongside the bank’s
existing process, with predictions hidden from reviewers during the pilot.

On the 854 held-out applications, the tree matched 843 decisions and KNN
matched 820. The tree also had higher approval F1 (0.9897 versus 0.9680).
Reviewers can trace each prediction through the tree’s threshold checks.

### How error costs affect the choice

| Disagreement with recorded decision | KNN | Tree | Potential cost if acted on |
| --- | ---: | ---: | --- |
| Predicted approval for a rejection | 18 | 7 | A policy exception could go unnoticed. |
| Predicted rejection for an approval | 16 | 4 | An applicant could face a delay or lose access to credit. |

The tree made 11 fewer errors of the first kind and 12 fewer of the second.
If each error type has a fixed positive cost, the tree costs less on this
sample regardless of which error is more expensive. Actual costs may vary
by application and loan amount. The dataset provides neither those costs
nor repayment outcomes, so it cannot establish financial savings.

### Checks before deployment

- Validate on recent bank applications from a later period. Confirm that
  all five inputs were available at decision time and that the recorded
  decisions reflect current policy.
- Check credit score quality and coverage. The tree relies heavily on this
  input. Route missing or invalid scores to a human reviewer.
- Review disagreements against policy and compare error rates across
  applicant groups where lawful. Historical decisions can carry bias even
  when a model reproduces them accurately.
- Set acceptable error rates and monitoring thresholds before the pilot.
  Keep lending decisions under human review. Assess repayment risk separately
  using observed repayment data before making claims about defaults.
