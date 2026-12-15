"""Choose the number of neighbors using the training split alone."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from loan_data import DATA_FILE, INPUTS, TARGET


def train_knn():
    train = pd.read_csv(DATA_FILE.parent / "processed" / "train.csv")

    # Keep self_employed as a 0/1 flag so a mismatch contributes 1 to squared distance.
    numeric = ["income_annum", "loan_amount", "loan_term", "cibil_score"]
    features = ColumnTransformer(
        [("scale", StandardScaler(), numeric)],
        remainder="passthrough",
    )

    # Each fold learns its own scaling parameters from its training rows.
    pipeline = Pipeline([
        ("features", features),
        ("knn", KNeighborsClassifier()),
    ])
    search = GridSearchCV(
        pipeline,
        param_grid={"knn__n_neighbors": [3, 5, 7, 9, 11]},
        scoring="f1",
        cv=5,
    )
    search.fit(train[INPUTS], train[TARGET])
    return search


if __name__ == "__main__":
    search = train_knn()
    results = search.cv_results_
    for params, score in zip(results["params"], results["mean_test_score"]):
        print(f"k={params['knn__n_neighbors']}: mean validation F1 = {score:.4f}")
    print(f"Selected k: {search.best_params_['knn__n_neighbors']}")
