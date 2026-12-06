"""Shared preprocessing for final_pipeline.ipynb and interpretability.ipynb."""
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

num_ftrs = ["lag_0", "lag_1", "lag_2", "lag_3", "lag_6", "lag_12"]
onehot_ftrs = ["state_code"]

# Candidate lag sets, tuned as a hyperparameter
lag_sets = [("lag_0",),
            ("lag_0", "lag_1", "lag_2", "lag_3"),
            ("lag_0", "lag_1", "lag_2", "lag_3", "lag_6"),
            ("lag_0", "lag_1", "lag_2", "lag_3", "lag_6", "lag_12")]


def make_preprocessor(lags=lag_sets[-1]):
    """One-hot the state; standardize the chosen lags (same order as `lags`)."""
    return ColumnTransformer(
        transformers=[
            ("onehot", OneHotEncoder(sparse_output=False, handle_unknown="ignore"), onehot_ftrs),
            ("std", StandardScaler(), list(lags))])
