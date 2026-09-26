"""
ml_model.py
-------------
A deliberately simple Machine Learning model: Linear Regression.

The idea: as we collect more weather records over time, temperature
tends to follow a rough pattern (e.g. across a day or a week). We
treat the ORDER the records were collected in as our input (record
number 0, 1, 2, 3...) and the temperature as what we're predicting.

This is intentionally basic — it's meant to demonstrate the ML
workflow (prepare -> train -> evaluate -> predict), not to be a
scientifically accurate forecaster.
"""

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

MIN_RECORDS = 5  # we refuse to train on fewer records than this


def prepare_data(df):
    """
    Turns the DataFrame into numeric arrays the model can use:
        X = record number (0, 1, 2, 3, ...)
        y = temperature at that record
    """
    df = df.dropna(subset=["temperature"]).reset_index(drop=True)
    X = np.arange(len(df)).reshape(-1, 1)
    y = df["temperature"].values
    return X, y


def train_model(X, y):
    """
    Trains a Linear Regression model and measures its accuracy
    using Mean Absolute Error (MAE) — the average number of degrees
    the model's predictions were off by.
    """
    if len(X) < MIN_RECORDS:
        raise ValueError(
            f"Not enough historical data to train the model.\n"
            f"Found {len(X)} record(s) for this city — need at least {MIN_RECORDS}.\n"
            f"Collect more weather records first."
        )

    if len(X) >= 10:
        # Enough data to properly hold out a test set.
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
    else:
        # With very little data, splitting further would leave almost
        # nothing to test on, so we train and test on the same set.
        X_train, X_test, y_train, y_test = X, X, y, y

    model = LinearRegression()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)

    return model, mae


def predict_temperature(model, next_index):
    """Predicts the temperature for the next record number."""
    next_X = np.array([[next_index]])
    prediction = model.predict(next_X)
    return prediction[0]


def evaluate_model(model, X, y):
    """Utility function: returns MAE of a model on any given data."""
    predictions = model.predict(X)
    return mean_absolute_error(y, predictions)
