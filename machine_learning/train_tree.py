"""Choose a decision tree split criterion and depth using the training split alone."""

import pandas as pd
from sklearn.model_selection import GridSearchCV
from sklearn.tree import DecisionTreeClassifier

from loan_data import DATA_FILE, INPUTS, TARGET
from validation import SCORING, print_validation_report


def train_tree():
    train = pd.read_csv(DATA_FILE.parent / "processed" / "train.csv")

    # Trees compare individual features to thresholds in their original units.
    search = GridSearchCV(
        DecisionTreeClassifier(random_state=42),
        param_grid={
            "criterion": ["gini", "entropy"],
            "max_depth": range(1, 31),
        },
        scoring=SCORING,
        refit="f1",
        cv=5,
    )
    search.fit(train[INPUTS], train[TARGET])
    return search


if __name__ == "__main__":
    search = train_tree()
    print_validation_report(search)
