"""Compare the two fitted models on the same held-out applications."""

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from loan_data import DATA_FILE, INPUTS, TARGET
from train_knn import train_knn
from train_tree import train_tree


def evaluate(actual, predicted):
    scores = {
        "Accuracy": accuracy_score(actual, predicted),
        "Precision": precision_score(actual, predicted),
        "Recall": recall_score(actual, predicted),
        "Specificity": recall_score(actual, predicted, pos_label=0),
        "F1": f1_score(actual, predicted),
    }
    matrix = pd.DataFrame(
        confusion_matrix(actual, predicted, labels=[0, 1]),
        index=["Actual rejection", "Actual approval"],
        columns=["Predicted rejection", "Predicted approval"],
    )
    return scores, matrix


def main():
    # Finish both training searches before loading the test set.
    models = {
        "KNN": train_knn().best_estimator_,
        "Decision tree": train_tree().best_estimator_,
    }
    test = pd.read_csv(DATA_FILE.parent / "processed" / "test.csv")
    results = {}
    for name, model in models.items():
        predicted = model.predict(test[INPUTS])
        results[name], matrix = evaluate(test[TARGET], predicted)
        print(f"\n{name} confusion matrix")
        print(matrix.to_string())

    print(f"\nTest scores for {len(test)} applications")
    scores = pd.DataFrame.from_dict(results, orient="index")
    print(scores.to_string(float_format="{:.4f}".format))


if __name__ == "__main__":
    main()
