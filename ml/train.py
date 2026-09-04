import os
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# ---------------------------------------------------------
# 1. Configuration
# ---------------------------------------------------------

RANDOM_STATE = 42

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "loan_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")


# ---------------------------------------------------------
# 2. Generate synthetic loan dataset
# ---------------------------------------------------------

np.random.seed(RANDOM_STATE)

N_SAMPLES = 5000

data = pd.DataFrame({
    "income": np.random.randint(25000, 200001, N_SAMPLES),
    "loan_amount": np.random.randint(10000, 500001, N_SAMPLES),
    "credit_score": np.random.randint(300, 851, N_SAMPLES),
    "employment_years": np.random.randint(0, 31, N_SAMPLES),
    "existing_debt": np.random.randint(0, 150001, N_SAMPLES),
    "dependents": np.random.randint(0, 6, N_SAMPLES),
    "education": np.random.choice(
        ["Graduate", "Not Graduate"],
        N_SAMPLES,
        p=[0.7, 0.3]
    ),
    "self_employed": np.random.choice(
        ["Yes", "No"],
        N_SAMPLES,
        p=[0.2, 0.8]
    ),
})


# ---------------------------------------------------------
# 3. Create loan approval target
# ---------------------------------------------------------

income = data["income"]
loan_amount = data["loan_amount"]
credit_score = data["credit_score"]
employment_years = data["employment_years"]
existing_debt = data["existing_debt"]

debt_to_income = existing_debt / income
loan_to_income = loan_amount / income

score = (
    0.45 * ((credit_score - 300) / 550)
    + 0.20 * (income / 200000)
    + 0.10 * (employment_years / 30)
    - 0.15 * np.clip(debt_to_income, 0, 2)
    - 0.10 * np.clip(loan_to_income, 0, 10)
)

# Add small random noise so the problem isn't perfectly deterministic
noise = np.random.normal(0, 0.08, N_SAMPLES)

final_score = score + noise

data["approved"] = (final_score > 0.25).astype(int)


# ---------------------------------------------------------
# 4. Save dataset
# ---------------------------------------------------------

data.to_csv(DATA_PATH, index=False)

print("=" * 60)
print("Dataset created successfully")
print("=" * 60)
print(f"Rows: {len(data)}")
print(f"Columns: {len(data.columns)}")
print(f"Dataset saved to: {DATA_PATH}")
print()


# ---------------------------------------------------------
# 5. Separate features and target
# ---------------------------------------------------------

X = data.drop("approved", axis=1)
y = data["approved"]


# ---------------------------------------------------------
# 6. Define feature types
# ---------------------------------------------------------

numeric_features = [
    "income",
    "loan_amount",
    "credit_score",
    "employment_years",
    "existing_debt",
    "dependents",
]

categorical_features = [
    "education",
    "self_employed",
]


# ---------------------------------------------------------
# 7. Preprocessing
# ---------------------------------------------------------

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features,
        ),
    ],
    remainder="passthrough",
)


# ---------------------------------------------------------
# 8. Create ML pipeline
# ---------------------------------------------------------

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=RANDOM_STATE,
    class_weight="balanced",
)


pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model),
    ]
)


# ---------------------------------------------------------
# 9. Train/test split
# ---------------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y,
)


# ---------------------------------------------------------
# 10. Train model
# ---------------------------------------------------------

print("Training model...")

pipeline.fit(X_train, y_train)

print("Model training completed.")
print()


# ---------------------------------------------------------
# 11. Make predictions
# ---------------------------------------------------------

y_pred = pipeline.predict(X_test)
y_probability = pipeline.predict_proba(X_test)[:, 1]


# ---------------------------------------------------------
# 12. Evaluate model
# ---------------------------------------------------------

accuracy = accuracy_score(y_test, y_pred)
roc_auc = roc_auc_score(y_test, y_probability)

print("=" * 60)
print("MODEL PERFORMANCE")
print("=" * 60)

print(f"Accuracy: {accuracy:.4f}")
print(f"ROC-AUC:  {roc_auc:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))


# ---------------------------------------------------------
# 13. Save trained pipeline
# ---------------------------------------------------------

joblib.dump(pipeline, MODEL_PATH)

print()
print("=" * 60)
print("MODEL SAVED")
print("=" * 60)
print(f"Model saved to: {MODEL_PATH}")
print("Training complete!")