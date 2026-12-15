"""Choose the number of neighbors using the training split alone."""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import make_scorer, recall_score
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
        scoring={
            "accuracy": "accuracy",
            "precision": "precision",
            "recall": "recall",
            # Specificity is recall for rejected applications (label 0).
            "specificity": make_scorer(recall_score, pos_label=0),
            "f1": "f1",
        },
        refit="f1",
        cv=5,
    )
    search.fit(train[INPUTS], train[TARGET])
    return search


if __name__ == "__main__":
    search = train_knn()
    results = pd.DataFrame(search.cv_results_)
    scores = pd.DataFrame({"k": results["param_knn__n_neighbors"]})
    for metric in search.scoring:
        scores[metric] = results[f"mean_test_{metric}"]

    print("Mean validation scores")
    print(scores.to_string(index=False, float_format="{:.4f}".format))

    # Identical rates can differ slightly when fold scores are averaged.
    print("\nBest k per metric")
    for metric in search.scoring:
        best = scores[metric].max()
        tied = np.isclose(scores[metric], best, rtol=0, atol=1e-12)
        winners = scores.loc[tied, "k"]
        print(f"{metric}: {', '.join(winners.astype(str))}")

    print(f"Selected k by F1: {search.best_params_['knn__n_neighbors']}")
