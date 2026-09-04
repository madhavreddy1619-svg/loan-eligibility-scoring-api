import os
import joblib
import pandas as pd


# ---------------------------------------------------------
# 1. Find the trained model
# ---------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")


# ---------------------------------------------------------
# 2. Load the trained model
# ---------------------------------------------------------

model = joblib.load(MODEL_PATH)

print("Model loaded successfully!")
print()


# ---------------------------------------------------------
# 3. Create a sample loan applicant
# ---------------------------------------------------------

applicant = pd.DataFrame([
    {
        "income": 85000,
        "loan_amount": 200000,
        "credit_score": 740,
        "employment_years": 8,
        "existing_debt": 25000,
        "dependents": 2,
        "education": "Graduate",
        "self_employed": "No",
    }
])


# ---------------------------------------------------------
# 4. Make prediction
# ---------------------------------------------------------

prediction = model.predict(applicant)[0]

probability = model.predict_proba(applicant)[0][1]


# ---------------------------------------------------------
# 5. Convert probability to eligibility score
# ---------------------------------------------------------

eligibility_score = round(probability * 100, 2)


# ---------------------------------------------------------
# 6. Determine decision
# ---------------------------------------------------------

if eligibility_score >= 65:
    decision = "Approved"
else:
    decision = "Rejected"


# ---------------------------------------------------------
# 7. Display result
# ---------------------------------------------------------

print("=" * 50)
print("LOAN ELIGIBILITY RESULT")
print("=" * 50)

print(f"Income:              ${applicant['income'][0]:,.2f}")
print(f"Loan Amount:         ${applicant['loan_amount'][0]:,.2f}")
print(f"Credit Score:        {applicant['credit_score'][0]}")
print(f"Employment Years:    {applicant['employment_years'][0]}")
print(f"Existing Debt:       ${applicant['existing_debt'][0]:,.2f}")

print()
print(f"Model Prediction:    {prediction}")
print(f"Eligibility Score:   {eligibility_score}%")
print(f"Decision:             {decision}")

print("=" * 50)