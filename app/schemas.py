from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class LoanApplication(BaseModel):
    income: float = Field(..., gt=0)
    loan_amount: float = Field(..., gt=0)
    credit_score: int = Field(..., ge=300, le=850)
    employment_years: int = Field(..., ge=0, le=50)
    existing_debt: float = Field(..., ge=0)
    dependents: int = Field(..., ge=0, le=20)
    education: str
    self_employed: str


class LoanPrediction(BaseModel):
    eligibility_score: float
    decision: str
    model_prediction: int


class ApplicantResponse(BaseModel):
    id: int
    income: float
    loan_amount: float
    credit_score: int
    employment_years: int
    existing_debt: float
    dependents: int
    education: str
    self_employed: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ScoringResultResponse(BaseModel):
    id: int
    applicant_id: int
    eligibility_score: float
    decision: str
    model_prediction: int
    model_version: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ApplicationDetailResponse(BaseModel):
    applicant: ApplicantResponse
    scoring_results: list[ScoringResultResponse]