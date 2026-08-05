# Reliability Analysis of Counteroffer Generation

- Generated applications: 10000
- Seed: 42
- Operational runtime deadline: 100 ms
- Reliability failure: a terminal denial when a policy-compliant alternative exists, or an invalid proposed counteroffer

| Strategy | False terminal denial | Opportunity recovery reliability | Counteroffer validity | Unsafe outcome | Correct terminal denial | Overall decision reliability | Mean distortion | Optimality gap | Deadline completion | Runtime ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deny_only | 100.0% | 0.0% | 100.0% | 0.0% | 100.0% | 71.4% | — | — | 100.0% | 0.000 |
| exhaustive_optimizer | 0.0% | 100.0% | 100.0% | 0.0% | 100.0% | 100.0% | 0.2630 | 0.0000 | 100.0% | 2.468 |
| fixed_heuristic | 74.8% | 25.2% | 7.2% | 92.8% | 0.0% | 7.2% | 0.1365 | 0.0426 | 100.0% | 0.012 |
| greedy_repair | 8.6% | 91.4% | 100.0% | 0.0% | 92.7% | 97.5% | 0.3074 | 0.0636 | 100.0% | 0.025 |
