# Submission checklist

This guide maps the [assignment](Validata%20Group_Python_ML%20Task%20%282%29.pdf)
to the implementation and verification steps. Both projects use Python 3.12.
The loan study runs independently of Flask and SQL Server.

## Part 1 - Bank management

| Requirement | Implementation and checks |
| --- | --- |
| SQL Server database and bank table | [Schema](bank_app/schema.sql) creates the database and a table with an integer primary key, name and location. [Compose](bank_app/compose.yaml) starts SQL Server and initializes the schema. |
| Flask CRUD routes | [Flask entry point](bank_app/app.py), [JSON routes](bank_app/api.py) and [database operations](bank_app/database.py) handle creation, listing, lookup, edits and deletion. |
| Add a bank through a form | [Browser routes](bank_app/web.py) serve the [add and edit form](bank_app/templates/bank_form.html) and process submissions. |
| List banks and show individual details | [Directory](bank_app/templates/banks.html) links to [details](bank_app/templates/bank.html) with the bank’s name and location. [Deletion](bank_app/templates/delete_bank.html) requires confirmation. |
| Python REST client and CRUD verification | [Requests client](bank_app/api_client.py) creates a temporary bank, checks both read routes, verifies the update and confirms a 404 after deletion. |
| Pytest coverage of Flask routes and methods | [Route matrix](bank_app/tests/README.md) lists the methods, expected responses and test files. [Database tests](bank_app/tests/test_database.py) and [client tests](bank_app/tests/test_api_client.py) cover the supporting code. |
| Comments and setup instructions | [Run locally](bank_app/README.md#run-locally) covers [dependencies](bank_app/requirements.txt), tests, database initialization and startup. Inline comments explain safeguards in the schema and client. |

The unit tests use mocks. For a live check, follow the setup guide and run
`python bank_app/api_client.py` in a second terminal. Open
[the bank directory](http://127.0.0.1:5000/banks), add a sample bank, open
its details, change its location and reload. Confirm the new location
persists, then delete the sample and check that it disappears from the list.

## Part 2 - Loan approval prediction

| Requirement | Deliverable and evidence |
| --- | --- |
| Application features and binary outcome | [Dataset and field definitions](machine_learning/README.md#dataset) cover income, loan amount, term, CIBIL score, self-employment and approval. [Inspection](machine_learning/inspect_data.py) checks data quality. |
| Preprocessed dataset and split | [Preparation code](machine_learning/prepare_data.py) encodes the binary fields, creates a stratified split and verifies [train.csv](machine_learning/data/processed/train.csv) and [test.csv](machine_learning/data/processed/test.csv) after export. |
| Train both models | [KNN](machine_learning/train_knn.py) and [decision tree](machine_learning/train_tree.py) select settings using five training folds and [shared metrics](machine_learning/validation.py). |
| Compare performance on unseen rows | [Evaluation](machine_learning/evaluate_models.py) reports accuracy, precision, recall, specificity, F1 and confusion matrices for the same 854 applications. |
| Identify influential features | [Permutation importance](machine_learning/feature_importance.py) measures the change in F1 when each input is shuffled. |
| Select a model and advise the bank | [Recommendation](machine_learning/README.md#model-recommendation) explains the decision tree pilot, error costs and checks before use. |
| Report findings and insights | [Two-page report](machine_learning/report.pdf) includes reproduction commands in section 3, results in sections 4-5 and the recommendation in section 6. |

Follow the [study instructions](machine_learning/README.md#inspect-the-data)
to reproduce the analysis. The target records loan decisions. Assessing
repayment risk would require additional outcome data.
