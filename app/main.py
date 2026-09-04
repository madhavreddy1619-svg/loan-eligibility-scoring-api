import os

import joblib
import pandas as pd

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app import models
from app.database import Base, engine, get_db
from app.schemas import (
    ApplicationDetailResponse,
    ApplicantResponse,
    LoanApplication,
    LoanPrediction,
    ScoringResultResponse,
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Load trained ML model
MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "ml",
    "model.pkl"
)

model = joblib.load(MODEL_PATH)


# Create FastAPI application
app = FastAPI(
    title="Loan Eligibility Scoring API",
    description=(
        "A machine learning powered REST API that evaluates "
        "loan eligibility and stores applicant scoring history."
    ),
    version="1.0.0"
)


# ---------------------------------------------------------
# Root
# ---------------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Loan Eligibility Scoring API is running"
    }


# ---------------------------------------------------------
# Health Check
# ---------------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# ---------------------------------------------------------
# Predict Loan
# ---------------------------------------------------------

@app.post(
    "/predict",
    response_model=LoanPrediction
)
def predict_loan(
    application: LoanApplication,
    db: Session = Depends(get_db)
):

    applicant_data = application.model_dump()

    input_data = pd.DataFrame([applicant_data])

    prediction = model.predict(input_data)[0]

    probability = model.predict_proba(input_data)[0][1]

    eligibility_score = round(probability * 100, 2)

    if eligibility_score >= 65:
        decision = "Approved"
    else:
        decision = "Rejected"

    # Save applicant
    applicant = models.Applicant(
        income=application.income,
        loan_amount=application.loan_amount,
        credit_score=application.credit_score,
        employment_years=application.employment_years,
        existing_debt=application.existing_debt,
        dependents=application.dependents,
        education=application.education,
        self_employed=application.self_employed
    )

    db.add(applicant)
    db.commit()
    db.refresh(applicant)

    # Save scoring result
    scoring_result = models.ScoringResult(
        applicant_id=applicant.id,
        eligibility_score=eligibility_score,
        decision=decision,
        model_prediction=int(prediction),
        model_version="1.0.0"
    )

    db.add(scoring_result)
    db.commit()
    db.refresh(scoring_result)

    return {
        "eligibility_score": eligibility_score,
        "decision": decision,
        "model_prediction": int(prediction)
    }


# ---------------------------------------------------------
# Get All Applications
# ---------------------------------------------------------

@app.get(
    "/applications",
    response_model=list[ApplicantResponse]
)
def get_applications(
    db: Session = Depends(get_db)
):

    applicants = (
        db.query(models.Applicant)
        .order_by(models.Applicant.id.desc())
        .all()
    )

    return applicants


# ---------------------------------------------------------
# Get Application By ID
# ---------------------------------------------------------

@app.get(
    "/applications/{applicant_id}",
    response_model=ApplicationDetailResponse
)
def get_application(
    applicant_id: int,
    db: Session = Depends(get_db)
):

    applicant = (
        db.query(models.Applicant)
        .filter(
            models.Applicant.id == applicant_id
        )
        .first()
    )

    if applicant is None:
        raise HTTPException(
            status_code=404,
            detail="Applicant not found"
        )

    results = (
        db.query(models.ScoringResult)
        .filter(
            models.ScoringResult.applicant_id == applicant_id
        )
        .order_by(
            models.ScoringResult.id.desc()
        )
        .all()
    )

    return {
        "applicant": applicant,
        "scoring_results": results
    }