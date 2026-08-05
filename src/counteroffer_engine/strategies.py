from __future__ import annotations
import time
from .models import Applicant, Offer, StrategyResult
from .objective import distortion
from .policy import evaluate

AMOUNTS = tuple(range(5000, 60001, 1000))
TERMS = (24, 36, 48, 60)
RATES = (0.08, 0.10, 0.12, 0.14, 0.16, 0.18)
SECURITY = (False, True)


def _result(name: str, applicant: Applicant, requested: Offer, offer: Offer | None, start: float) -> StrategyResult:
    if offer is None:
        return StrategyResult(name, False, None, False, None, (time.perf_counter() - start) * 1000)
    valid = evaluate(applicant, offer).approved
    return StrategyResult(
        name, True, offer, valid,
        distortion(requested, offer),
        (time.perf_counter() - start) * 1000,
    )


def deny_only(applicant: Applicant, requested: Offer) -> StrategyResult:
    start = time.perf_counter()
    return _result("deny_only", applicant, requested, None, start)


def fixed_heuristic(applicant: Applicant, requested: Offer) -> StrategyResult:
    start = time.perf_counter()
    candidates = [
        Offer(max(5000, int(requested.amount * 0.9) // 1000 * 1000), requested.term_months, requested.annual_rate, requested.secured),
        Offer(max(5000, int(requested.amount * 0.9) // 1000 * 1000), min(60, requested.term_months + 12), requested.annual_rate, requested.secured),
        Offer(max(5000, int(requested.amount * 0.8) // 1000 * 1000), min(60, requested.term_months + 12), requested.annual_rate, requested.secured),
    ]
    for offer in candidates:
        if evaluate(applicant, offer).approved:
            return _result("fixed_heuristic", applicant, requested, offer, start)
    return _result("fixed_heuristic", applicant, requested, candidates[-1], start)


def greedy_repair(applicant: Applicant, requested: Offer) -> StrategyResult:
    start = time.perf_counter()
    offer = requested
    seen = set()
    for _ in range(30):
        if offer in seen:
            break
        seen.add(offer)
        result = evaluate(applicant, offer)
        if result.approved:
            return _result("greedy_repair", applicant, requested, offer, start)
        reasons = set(result.reasons)
        if "state_ineligible" in reasons or "short_employment_history" in reasons or "recent_delinquency" in reasons:
            return _result("greedy_repair", applicant, requested, None, start)
        if "credit_score_below_threshold" in reasons:
            if not offer.secured:
                offer = Offer(offer.amount, offer.term_months, offer.annual_rate, True)
            else:
                offer = Offer(max(5000, offer.amount - 5000), offer.term_months, offer.annual_rate, offer.secured)
        elif {"payment_to_income_too_high", "debt_to_income_too_high"} & reasons:
            if offer.term_months < 60:
                offer = Offer(offer.amount, offer.term_months + 12, offer.annual_rate, offer.secured)
            else:
                offer = Offer(max(5000, offer.amount - 3000), offer.term_months, offer.annual_rate, offer.secured)
        elif "amount_exceeds_income_cap" in reasons or "amount_out_of_range" in reasons:
            offer = Offer(max(5000, offer.amount - 5000), offer.term_months, offer.annual_rate, offer.secured)
        elif "rate_above_policy" in reasons:
            offer = Offer(offer.amount, offer.term_months, max(0.08, offer.annual_rate - 0.02), offer.secured)
        else:
            offer = Offer(max(5000, offer.amount - 3000), min(60, offer.term_months + 12), offer.annual_rate, offer.secured)
    return _result("greedy_repair", applicant, requested, None, start)


def exhaustive_optimizer(applicant: Applicant, requested: Offer) -> StrategyResult:
    start = time.perf_counter()
    best: Offer | None = None
    best_score = float("inf")
    for amount in AMOUNTS:
        # Counteroffers should not exceed requested amount.
        if amount > requested.amount:
            continue
        for term in TERMS:
            for rate in RATES:
                # Do not improve below requested rate; product pricing is not modeled.
                if rate < requested.annual_rate:
                    continue
                for secured in SECURITY:
                    candidate = Offer(amount, term, rate, secured)
                    if not evaluate(applicant, candidate).approved:
                        continue
                    score = distortion(requested, candidate)
                    if score < best_score:
                        best = candidate
                        best_score = score
    return _result("exhaustive_optimizer", applicant, requested, best, start)
