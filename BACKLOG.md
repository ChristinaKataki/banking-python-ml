# Validata backlog

Work down the list, finishing the bank app before
starting the independent loan study. Each checkbox describes a result we can
verify. Check it off in the PR that delivers it.

## Foundations

- [x] **VAL-001 — Sketch the project.** Agree on a small folder layout and draw how a request to list banks travels from the browser to SQL Server and back.
- [x] **VAL-002 — Set up Python.** Verify that a fresh virtual environment can install the documented dependencies and run pytest.

## Bank app · Database

- [x] **VAL-003 — Design the banks table.** Choose types and constraints for the primary key `id`, `name` and `location`. Explain which values are required.
- [x] **VAL-004 — Initialize SQL Server.** Provide a script that creates the database and table. Verify a second run preserves existing rows.
- [x] **VAL-005 — Connect from Python.** Read connection settings outside source control, run a test query and close the connection.

## Bank app · Flask and REST API

Write a pytest test with each route. Follow one bank through the four operations.

- [x] **VAL-006 — Start Flask.** Document the launch command and verify a local request gets a response.
- [x] **VAL-007 — Create.** Submit a name and location and verify the saved bank receives a unique ID.
- [x] **VAL-008 — Read.** List all banks, handle an empty list and retrieve one bank by ID with its name and location.
- [x] **VAL-009 — Update.** Edit a bank and read it back to confirm its ID stayed the same.
- [x] **VAL-010 — Delete.** Remove one bank and verify the others remain available.
- [x] **VAL-011 — Handle errors.** Test blank fields, malformed requests and unknown IDs. Return clear errors without changing stored data.

## Bank app · Browser and Python client

- [x] **VAL-012 — List banks.** Show saved banks in a browser with a link to each bank and a helpful message when the list is empty.
- [x] **VAL-013 — Add and edit.** Save valid forms and show field errors while preserving the user's input.
- [x] **VAL-014 — View and delete.** Show a bank's details and verify both cancelling and confirming deletion.
- [x] **VAL-015 — Call the API from Python.** Use Requests in a standalone script to create, read, update and delete a test bank. Check each response.

## Bank app · Verification and handoff

- [x] **VAL-016 — Review tests.** Match every Flask route and HTTP method to pytest unit tests and fill gaps in success and error cases.
- **VAL-017 — Rejected.** The live workflow was verified. The optional automated test remains in [closed PR #20](https://github.com/ChristinaKataki/validata/pull/20) for future reference.
- [x] **VAL-018 — Write setup instructions.** Cover dependencies, database initialization, configuration, startup, the client and tests in the README.

## Loan study · Data

- [ ] **VAL-019 — Choose data.** Document the source or generation method, the meaning of each input and which value means approved.
- [ ] **VAL-020 — Inspect the data.** Summarize missing values, duplicates, unusual values and the balance of approvals and rejections.
- [ ] **VAL-021 — Prepare the split.** Create repeatable training and test sets. Learn missing-value replacements, category encoding and scaling from training data alone.
- [ ] **VAL-022 — Export prepared data.** Save the processed splits with labels and verify they reload with the expected columns and row counts.

## Loan study · Models and findings

- [ ] **VAL-023 — Train K-nearest neighbors (KNN).** Explain how nearby examples vote and choose the number of neighbors using training data.
- [ ] **VAL-024 — Train a decision tree.** Explain one decision path and choose a depth using training data.
- [ ] **VAL-025 — Compare results.** Report accuracy, precision, recall and F1 for both models on the same held-out test rows. Explain what each type of mistake means.
- [ ] **VAL-026 — Examine feature importance.** Identify influential inputs and explain why importance alone cannot establish cause.
- [ ] **VAL-027 — Recommend a model.** Justify the choice using the results and error costs. Describe limitations and what the bank should verify before use.

## Delivery

- [ ] **VAL-028 — Write the report.** Summarize the data, methods, comparison and recommendations. Include instructions to reproduce the results.
- [ ] **VAL-029 — Check the brief.** Match each [PDF requirement](Validata%20Group_Python_ML%20Task%20%282%29.pdf) to a file, test or report section and resolve any gaps.
- [ ] **VAL-030 — Rehearse delivery.** Follow the README in a clean environment, run the app and tests, and regenerate the loan study results.

## Optional follow-ups

- [ ] **VAL-031 — Track bank creation and modification times.** Store `created_at` and `updated_at` as SQL Server `DATETIMEOFFSET(3)` values. Verify both use the UTC offset (`+00:00`) after inserts and edits. Verify that inserting a bank sets both and editing it refreshes only `updated_at`.
- [ ] **VAL-032 — Evaluate simpler local SQL Server setup.** From a fresh checkout, compare manual app login creation, automatic provisioning and reusing the local administrator login. Assess a fixed development password versus a generated one. Record the steps to reach a successful `python -m bank_app.database` check, the permissions each option grants and the risks of shared credentials. Recommend whether to change the defaults.
