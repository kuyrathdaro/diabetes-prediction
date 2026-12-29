"""Gradient boosting: many small decision trees. Finds patterns that logistic regression can't,
such as a value that matters more at some ages, but its reasoning is harder to follow."""
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline


def build_boosting():
    # Small trees and slow learning, so it doesn't memorise the 768 people of the lab data.
    return make_pipeline(HistGradientBoostingClassifier(
        learning_rate=0.05, max_iter=100, max_leaf_nodes=8, min_samples_leaf=20, l2_regularization=1.0, random_state=0,
    ))
