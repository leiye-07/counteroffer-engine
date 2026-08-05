# Reliability Analysis of Policy-Constrained Counteroffer Generation

This repository evaluates counteroffer generation as a **decision-reliability problem** in automated underwriting.

A terminal denial is treated as a reliability failure when the requested offer is rejected even though at least one policy-compliant alternative exists in the bounded offer space. A proposed counteroffer is also a reliability failure when it violates underwriting policy.

## Strategies

1. **Deny only** — always terminates after the requested offer is rejected.
2. **Fixed heuristic** — applies predetermined amount and term modifications.
3. **Greedy repair** — iteratively adjusts the offer according to current policy violations.
4. **Exhaustive optimizer** — enumerates the bounded offer space and selects the valid offer with minimum distortion from the request.

## RAMS-oriented reliability metrics

- **False terminal denial rate:** recoverable denials for which the strategy fails to return a valid alternative.
- **Opportunity recovery reliability:** recoverable denials successfully converted into valid counteroffers.
- **Counteroffer validity:** proposed counteroffers satisfying every underwriting constraint.
- **Unsafe outcome rate:** invalid counteroffers returned as proposed outcomes.
- **Correct terminal denial rate:** unrecoverable applications correctly terminated without an offer.
- **Overall decision reliability:** valid counteroffers plus correct terminal denials, divided by all rejected requests.
- **Deadline completion rate:** decisions completed within the configured operational deadline.
- **Distortion and optimality gap:** secondary quality measures applied only to valid recoveries.

The bounded exhaustive optimizer serves as the experimental oracle. Results establish behavior only within the modeled policy and offer domain.

## Run

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m counteroffer_engine.experiment \
  --cases 10000 --seed 42 --output artifacts
```
