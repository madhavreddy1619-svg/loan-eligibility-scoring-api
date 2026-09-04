from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert "Loan Eligibility Scoring API" in response.json()["message"]


def test_predict():
    payload = {
        "income": 85000,
        "loan_amount": 200000,
        "credit_score": 740,
        "employment_years": 8,
        "existing_debt": 25000,
        "dependents": 2,
        "education": "Graduate",
        "self_employed": "No"
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert "eligibility_score" in data
    assert "decision" in data
    assert "model_prediction" in data

    assert 0 <= data["eligibility_score"] <= 100
    assert data["decision"] in ["Approved", "Rejected"]
    assert data["model_prediction"] in [0, 1]


def test_invalid_credit_score():
    payload = {
        "income": 85000,
        "loan_amount": 200000,
        "credit_score": 900,
        "employment_years": 8,
        "existing_debt": 25000,
        "dependents": 2,
        "education": "Graduate",
        "self_employed": "No"
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_invalid_income():
    payload = {
        "income": -1000,
        "loan_amount": 200000,
        "credit_score": 740,
        "employment_years": 8,
        "existing_debt": 25000,
        "dependents": 2,
        "education": "Graduate",
        "self_employed": "No"
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_get_applications():
    response = client.get("/applications")

    assert response.status_code == 200
    assert isinstance(response.json(), list)