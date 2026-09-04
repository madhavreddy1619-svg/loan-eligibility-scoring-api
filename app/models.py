from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Applicant(Base):
    __tablename__ = "applicants"

    id = Column(Integer, primary_key=True, index=True)

    income = Column(Float, nullable=False)
    loan_amount = Column(Float, nullable=False)
    credit_score = Column(Integer, nullable=False)
    employment_years = Column(Integer, nullable=False)
    existing_debt = Column(Float, nullable=False)
    dependents = Column(Integer, nullable=False)
    education = Column(String, nullable=False)
    self_employed = Column(String, nullable=False)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    scoring_results = relationship(
        "ScoringResult",
        back_populates="applicant"
    )


class ScoringResult(Base):
    __tablename__ = "scoring_results"

    id = Column(Integer, primary_key=True, index=True)

    applicant_id = Column(
        Integer,
        ForeignKey("applicants.id"),
        nullable=False
    )

    eligibility_score = Column(Float, nullable=False)
    decision = Column(String, nullable=False)
    model_prediction = Column(Integer, nullable=False)

    model_version = Column(
        String,
        default="1.0.0"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    applicant = relationship(
        "Applicant",
        back_populates="scoring_results"
    )