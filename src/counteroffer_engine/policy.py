from __future__ import annotations
import math
from .models import Applicant, Offer, PolicyResult

ALLOWED_STATES = {"CA", "NV", "AZ", "OR", "WA"}
MAX_TERM = 60
MIN_AMOUNT = 5000
MAX_AMOUNT = 60000


def monthly_payment(amount: int, annual_rate: float, term_months: int) -> float:
    r = annual_rate / 12.0
    if r == 0:
        return amount / term_months
    return amount * r * (1 + r) ** term_months / ((1 + r) ** term_months - 1)


def evaluate(applicant: Applicant, offer: Offer) -> PolicyResult:
    reasons: list[str] = []
    if applicant.state not in ALLOWED_STATES:
        reasons.append("state_ineligible")
    if offer.amount < MIN_AMOUNT or offer.amount > MAX_AMOUNT:
        reasons.append("amount_out_of_range")
    if offer.term_months not in {24, 36, 48, 60}:
        reasons.append("term_not_allowed")
    if applicant.employment_months < 6:
        reasons.append("short_employment_history")
    if applicant.delinquencies > 1:
        reasons.append("recent_delinquency")

    min_score = 640
    if offer.amount > 40000:
        min_score = 700
    elif offer.amount > 25000:
        min_score = 670
    if offer.secured:
        min_score -= 20
    if applicant.credit_score < min_score:
        reasons.append("credit_score_below_threshold")

    max_rate = 0.18 if applicant.credit_score < 680 else 0.14
    if offer.annual_rate > max_rate:
        reasons.append("rate_above_policy")

    payment = monthly_payment(offer.amount, offer.annual_rate, offer.term_months)
    pti = payment / applicant.monthly_income
    dti = (applicant.monthly_debt + payment) / applicant.monthly_income
    max_pti = 0.18 if not offer.secured else 0.21
    max_dti = 0.45 if not offer.secured else 0.50
    if pti > max_pti:
        reasons.append("payment_to_income_too_high")
    if dti > max_dti:
        reasons.append("debt_to_income_too_high")

    # Amount-to-income cap; secured loans get a wider cap.
    annual_income = applicant.monthly_income * 12
    amount_cap = annual_income * (0.75 if not offer.secured else 1.0)
    if offer.amount > amount_cap:
        reasons.append("amount_exceeds_income_cap")

    return PolicyResult(
        approved=not reasons,
        reasons=tuple(reasons),
        monthly_payment=payment,
        payment_to_income=pti,
        total_dti=dti,
    )
