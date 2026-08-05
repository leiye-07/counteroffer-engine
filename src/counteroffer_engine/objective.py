from __future__ import annotations
from .models import Offer

# Applicant-centered weighted distance. Amount reductions are penalized most.
def distortion(requested: Offer, candidate: Offer) -> float:
    amount_loss = max(0.0, requested.amount - candidate.amount) / requested.amount
    term_change = abs(candidate.term_months - requested.term_months) / max(requested.term_months, 1)
    rate_increase = max(0.0, candidate.annual_rate - requested.annual_rate) / max(requested.annual_rate, 0.01)
    security_change = 1.0 if candidate.secured != requested.secured else 0.0
    return 0.55 * amount_loss + 0.20 * term_change + 0.15 * rate_increase + 0.10 * security_change
