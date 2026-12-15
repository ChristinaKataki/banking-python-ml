"""Measure how much each fitted model relies on each input."""

import pandas as pd
from sklearn.inspection import permutation_importance

from loan_data import DATA_FILE, INPUTS, TARGET
from train_knn import train_knn
from train_tree import train_tree


def measure_importance(model, test):
    # Reuse the same shuffles for both models so their scores are comparable.
    result = permutation_importance(
        model,
        test[INPUTS],
        test[TARGET],
        scoring="f1",
        n_repeats=30,
        random_state=42,
    )
    scores = pd.DataFrame({
        "Input": INPUTS,
        "Mean F1 drop": result.importances_mean,
        "Std. dev.": result.importances_std,
    })
    return scores.sort_values("Mean F1 drop", ascending=False)


def main():
    models = {
        "KNN": train_knn().best_estimator_,
        "Decision tree": train_tree().best_estimator_,
    }
    test = pd.read_csv(DATA_FILE.parent / "processed" / "test.csv")
    for name, model in models.items():
        scores = measure_importance(model, test)
        print(f"\n{name} permutation importance")
        print(scores.to_string(index=False, float_format="{:.4f}".format))


if __name__ == "__main__":
    main()
