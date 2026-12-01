
from pymongo import MongoClient, UpdateOne
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score
)
import joblib

# MongoDB configuration
MONGO_URI = "mongodb://127.0.0.1:27017/"
DATABASE_NAME = "bank_marketing_db"
COLLECTION_NAME = "customers"
PREDICTION_COLLECTION_NAME = "customer_predictions"

# Connect to MongoDB
client = MongoClient(MONGO_URI)

try:
    client.admin.command("ping")
    print("Connected to MongoDB successfully!")

    db = client[DATABASE_NAME]
    collection = db[COLLECTION_NAME]

    # Step 1: Load customer records, including their MongoDB IDs
    records = list(collection.find({}))

    if not records:
        raise ValueError("No customer records found in MongoDB.")

    df = pd.DataFrame(records)

    # Preserve IDs to link predictions to their original customers
    customer_ids = df["_id"].copy()

    # Remove MongoDB IDs from model features
    df = df.drop(columns=["_id"])

    print("Records loaded:", len(df))
    print("Columns loaded:", len(df.columns))

    # Step 2: Remove duration 
    df = df.drop(columns=["duration"])

    # Separate features and target
    X = df.drop(columns=["y"])
    y = df["y"].map({"no": 0, "yes": 1})

    if y.isna().any():
        raise ValueError("Unexpected values found in target column 'y'.")

    # Identify categorical and numerical columns
    categorical_columns = X.select_dtypes(
        include=["str", "object", "category"]
    ).columns.tolist()

    numerical_columns = X.select_dtypes(
        include=["number"]
    ).columns.tolist()

    # Convert categorical data into numeric features
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_columns
            ),
            ("numerical", "passthrough", numerical_columns)
        ]
    )

    # Step 3: Split features, labels, and customer IDs together
    (
        X_train,
        X_test,
        y_train,
        y_test,
        ids_train,
        ids_test
    ) = train_test_split(
        X,
        y,
        customer_ids,
        test_size=0.2,
        random_state=0,
        stratify=y
    )

    # Step 4: Create and train the Random Forest model
    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=200, #uses 200 decision trees
                    class_weight="balanced",
                    random_state=42,
                    n_jobs=-1
                )
            )
        ]
    )

    print("\nTraining the Random Forest model...")
    model.fit(X_train, y_train)

    # Save the trained machine learning pipeline
    joblib.dump(model, "random_forest_model.joblib")

    print("Trained model saved as random_forest_model.joblib")

    # Step 5: Evaluate the model
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    print("\nMODEL EVALUATION")
    print("=" * 50)
    print(f"Training records: {len(X_train)}")
    print(f"Testing records: {len(X_test)}")
    print(f"Features before encoding: {X.shape[1]}")
    print("Excluded feature: duration")

    print(f"\nAccuracy: {accuracy_score(y_test, y_pred):.4f}")
    print(f"ROC-AUC:  {roc_auc_score(y_test, y_prob):.4f}")

    print("\nClassification report:")
    print(
        classification_report(
            y_test,
            y_pred,
            labels=[0, 1],
            target_names=["no", "yes"],
            zero_division=0
        )
    )

    print("Confusion matrix (actual rows, predicted columns):")
    print(confusion_matrix(y_test, y_pred, labels=[0, 1]))

    # Step 6: Compare probability thresholds
    print("\nTHRESHOLD COMPARISON")
    print("=" * 50)

    for threshold in [0.50, 0.40, 0.30, 0.25]:
        threshold_pred = (y_prob >= threshold).astype(int)

        precision = precision_score(
            y_test, threshold_pred, zero_division=0
        )
        recall = recall_score(
            y_test, threshold_pred, zero_division=0
        )
        f1 = f1_score(
            y_test, threshold_pred, zero_division=0
        )

        print(f"\nThreshold: {threshold:.2f}")
        print(f"Predicted subscribers: {threshold_pred.sum()}")
        print(f"Precision (yes): {precision:.3f}")
        print(f"Recall (yes):    {recall:.3f}")
        print(f"F1-score (yes):  {f1:.3f}")

    # Step 7: Prepare predictions for MongoDB
    selected_threshold = 0.40

    test_predictions = (y_prob >= selected_threshold).astype(int)

    predictions_collection = db[PREDICTION_COLLECTION_NAME]
    prediction_operations = []

    for customer_id, predicted, probability, actual in zip(
        ids_test,
        test_predictions,
        y_prob,
        y_test
    ):
        prediction_document = {
            "customer_id": customer_id,
            "predicted_subscription": (
                "yes" if predicted == 1 else "no"
            ),
            "probability_yes": round(float(probability), 4),
            "threshold": selected_threshold,
            "actual_subscription": (
                "yes" if actual == 1 else "no"
            ),
            "dataset_split": "test",
            "model": "RandomForestClassifier"
        }

        # Update the existing prediction or insert it if new
        prediction_operations.append(
            UpdateOne(
                {
                    "customer_id": customer_id,
                    "threshold": selected_threshold
                },
                {"$set": prediction_document},
                upsert=True
            )
        )

    # Step 8: Save predictions without duplicating matching records
    if prediction_operations:
        result = predictions_collection.bulk_write(
            prediction_operations
        )

        print("\nPREDICTIONS SAVED TO MONGODB")
        print("=" * 50)
        print("Prediction collection:", PREDICTION_COLLECTION_NAME)
        print("Test customers processed:", len(prediction_operations))
        print("New predictions inserted:", len(result.upserted_ids))
        print("Existing predictions modified:", result.modified_count)
        print(
            "Total prediction documents:",
            predictions_collection.count_documents({})
        )

finally:
    client.close()
    print("\nMongoDB connection closed.")