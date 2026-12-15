"""Choose a decision tree depth using the training split alone."""

import numpy as np
import pandas as pd
from sklearn.metrics import make_scorer, recall_score
from sklearn.model_selection import GridSearchCV
from sklearn.tree import DecisionTreeClassifier

from loan_data import DATA_FILE, INPUTS, TARGET


def train_tree():
    train = pd.read_csv(DATA_FILE.parent / "processed" / "train.csv")

    # Trees compare individual features to thresholds in their original units.
    search = GridSearchCV(
        DecisionTreeClassifier(random_state=42),
        param_grid={"max_depth": range(1, 31)},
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
    search = train_tree()
    results = pd.DataFrame(search.cv_results_)
    scores = pd.DataFrame({"depth": results["param_max_depth"]})
    for metric in search.scoring:
        scores[metric] = results[f"mean_test_{metric}"]

    print("Mean validation scores")
    print(scores.to_string(index=False, float_format="{:.4f}".format))

    # Identical rates can differ slightly when fold scores are averaged.
    print("\nBest depth per metric")
    for metric in search.scoring:
        best = scores[metric].max()
        tied = np.isclose(scores[metric], best, rtol=0, atol=1e-12)
        winners = scores.loc[tied, "depth"]
        print(f"{metric}: {', '.join(winners.astype(str))}")

    print(f"Selected depth by F1: {search.best_params_['max_depth']}")
