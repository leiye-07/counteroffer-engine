from __future__ import annotations
import random
from .models import Applicant, Offer


def generate_case(rng: random.Random, index: int) -> tuple[Applicant, Offer]:
    applicant = Applicant(
        applicant_id=f"A-{index:06d}",
        monthly_income=rng.randrange(2500, 10001, 100),
        monthly_debt=rng.randrange(0, 4501, 100),
        credit_score=rng.randrange(600, 781, 5),
        employment_months=rng.randrange(3, 121),
        delinquencies=rng.choices([0, 1, 2, 3], weights=[70, 20, 7, 3], k=1)[0],
        state=rng.choices(["CA", "NV", "AZ", "OR", "WA", "TX"], weights=[22, 15, 15, 14, 14, 20], k=1)[0],
    )
    requested = Offer(
        amount=rng.randrange(10000, 60001, 1000),
        term_months=rng.choice([24, 36, 48]),
        annual_rate=rng.choice([0.08, 0.10, 0.12, 0.14, 0.16]),
        secured=False,
    )
    return applicant, requested
