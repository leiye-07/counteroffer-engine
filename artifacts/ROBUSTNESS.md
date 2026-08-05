# Reliability Robustness Results

- Seeds: 5
- Cases per seed: 1000

| Strategy | Recoverable denials | False terminal denial | Recovery reliability | Counteroffer validity | Unsafe outcome | Correct terminal denial | Overall reliability | Deadline completion |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| deny_only | 27.6% ± 1.0% | 100.0% ± 0.0% | 0.0% ± 0.0% | 100.0% ± 0.0% | 0.0% ± 0.0% | 100.0% ± 0.0% | 72.4% ± 1.0% | 100.0% ± 0.0% |
| exhaustive_optimizer | 27.6% ± 1.0% | 0.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 0.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% | 100.0% ± 0.0% |
| fixed_heuristic | 27.6% ± 1.0% | 73.6% ± 2.6% | 26.4% ± 2.6% | 7.3% ± 0.9% | 92.7% ± 0.9% | 0.0% ± 0.0% | 7.3% ± 0.9% | 100.0% ± 0.0% |
| greedy_repair | 27.6% ± 1.0% | 7.9% ± 1.2% | 92.1% ± 1.2% | 100.0% ± 0.0% | 0.0% ± 0.0% | 92.5% ± 0.5% | 97.8% ± 0.3% | 100.0% ± 0.0% |
