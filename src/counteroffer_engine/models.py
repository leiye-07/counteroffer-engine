from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class Decision(str, Enum):
    APPROVE = "approve"
    DENY = "deny"
    COUNTEROFFER = "counteroffer"

@dataclass(frozen=True)
class Applicant:
    applicant_id: str
    monthly_income: int
    monthly_debt: int
    credit_score: int
    employment_months: int
    delinquencies: int
    state: str

@dataclass(frozen=True)
class Offer:
    amount: int
    term_months: int
    annual_rate: float
    secured: bool

@dataclass(frozen=True)
class PolicyResult:
    approved: bool
    reasons: tuple[str, ...]
    monthly_payment: float
    payment_to_income: float
    total_dti: float

@dataclass(frozen=True)
class StrategyResult:
    strategy: str
    found: bool
    offer: Offer | None
    policy_valid: bool
    distortion: float | None
    runtime_ms: float
