
import joblib
import pandas as pd

# Load the saved machine learning pipeline
model = joblib.load("random_forest_model.joblib")

print("Saved model loaded successfully!")

# Create one example customer using the original feature names.
# The duration column is intentionally excluded.
sample_customer = pd.DataFrame([{
    "age": 35,
    "job": "management",
    "marital": "married",
    "education": "tertiary",
    "default": "no",
    "balance": 1500,
    "housing": "yes",
    "loan": "no",
    "contact": "cellular",
    "day": 15,
    "month": "may",
    "campaign": 2,
    "pdays": -1,
    "previous": 0,
    "poutcome": "unknown"
}])

# Predict the subscription probability
probability_yes = model.predict_proba(sample_customer)[0][1]

# Use the same threshold as the main project
threshold = 0.40
prediction = "yes" if probability_yes >= threshold else "no"

print("Predicted subscription:", prediction)
print(f"Probability of subscription: {probability_yes:.2%}")
print("Threshold:", threshold)
