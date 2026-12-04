"""Shared preprocessing for final_pipeline.ipynb and interpretability.ipynb.

The class lives here (not in a notebook) so saved models can be loaded
with a plain `import pipeline_utils` from src/.
"""
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

num_ftrs = ["lag_0", "lag_1", "lag_2", "lag_3", "lag_6", "lag_12"]
onehot_ftrs = ["state_code"]

# Candidate lag sets, tuned as a hyperparameter
lag_sets = [("lag_0",),
            ("lag_0", "lag_1", "lag_2", "lag_3"),
            ("lag_0", "lag_1", "lag_2", "lag_3", "lag_6"),
            ("lag_0", "lag_1", "lag_2", "lag_3", "lag_6", "lag_12")]


class LagSelector(BaseEstimator, TransformerMixin):
    """Keep only the lag columns in `lags` (a tunable hyperparameter)."""
    def __init__(self, lags=lag_sets[-1]):
        self.lags = lags

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return X[list(self.lags)]

    def get_feature_names_out(self, input_features=None):
        return np.array(self.lags, dtype=object)


def make_preprocessor(lags=lag_sets[-1], num_ftrs=num_ftrs, onehot_ftrs=onehot_ftrs):
    """One-hot the state; keep the chosen lags and standardize them."""
    return ColumnTransformer(
        transformers=[
            ("onehot", OneHotEncoder(sparse_output=False, handle_unknown="ignore"), onehot_ftrs),
            ("std", make_pipeline(LagSelector(lags), StandardScaler()), num_ftrs)])
