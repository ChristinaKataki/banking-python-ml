"""Scoring and validation reports shared by both loan models."""

import numpy as np
import pandas as pd
from sklearn.metrics import make_scorer, recall_score


SCORING = {
    "accuracy": "accuracy",
    "precision": "precision",
    "recall": "recall",
    # Specificity is recall for rejected applications (label 0).
    "specificity": make_scorer(recall_score, pos_label=0),
    "f1": "f1",
}


def get_validation_scores(search):
    results = search.cv_results_
    scores = pd.DataFrame(results["params"])
    scores = scores.rename(columns={"knn__n_neighbors": "k"})
    for metric in SCORING:
        scores[metric] = results[f"mean_test_{metric}"]
    return scores


def print_best_per_metric(scores):
    print("\nBest parameters per metric")
    parameters = scores.drop(columns=list(SCORING))
    for metric in SCORING:
        best = scores[metric].max()
        # Fold averages can differ by a rounding error even for tied rates.
        tied = np.isclose(scores[metric], best, rtol=0, atol=1e-12)
        print(f"{metric}:")
        print(parameters.loc[tied].to_string(index=False))


def print_validation_report(search):
    scores = get_validation_scores(search)
    print("Mean validation scores")
    print(scores.to_string(index=False, float_format="{:.4f}".format))
    print_best_per_metric(scores)
    print("\nSelected by F1")
    print(scores.iloc[[search.best_index_]].to_string(index=False, float_format="{:.4f}".format))
