# Evaluation (10 faulty-app runs, 0 clean-app runs; conditions b4)

## bookstack / b4

| Metric | Value | 95% interval |
|---|---|---|
| Precision, per finding | 80% (91/114) | 71%-87% |
| Precision, per distinct issue | 65% (24/37) | 47%-80% |
| Precision, gate-confirmed | 86% (42/49) | 73%-94% |
| Precision, confirmed minus judge rejects | 89% (42/47) | 77%-96% |
| Findings per distinct issue | 3.08 | |
| Total recall per run | 46%, 46%, 46%, 62%, 54% | |
| Oracle-conditioned recall per run | 46%, 46%, 46%, 62%, 54% | |
| Faults found in any run | 8/13 | |
| F0.5 (distinct precision, median recall) | 0.6 | |
| Gate recall loss | 0.3636 | |

Recall funnel (passed / measured, fault x run):

| S1_reached | S2_triggered | S3_observed | S4_armed | S5_flagged | S6_confirmed | S7_matched |
|---|---|---|---|---|---|---|
| 15/25 | 44/65 | 0/0 | 0/0 | 40/65 | 34/65 | 33/65 |

First failed stage: {'S5_flagged': 12, 'S2_triggered': 10, 'found': 33, 'S1_reached': 10}

## realworld / b4

| Metric | Value | 95% interval |
|---|---|---|
| Precision, per finding | 96% (70/73) | 88%-99% |
| Precision, per distinct issue | 93% (13/14) | 66%-100% |
| Precision, gate-confirmed | 100% (50/50) | 93%-100% |
| Precision, confirmed minus judge rejects | 100% (49/49) | 93%-100% |
| Findings per distinct issue | 5.21 | |
| Total recall per run | 62%, 62%, 62%, 75%, 88% | |
| Oracle-conditioned recall per run | 62%, 62%, 62%, 75%, 88% | |
| Faults found in any run | 7/8 | |
| F0.5 (distinct precision, median recall) | 0.8464 | |
| Gate recall loss | 0.25 | |

Recall funnel (passed / measured, fault x run):

| S1_reached | S2_triggered | S3_observed | S4_armed | S5_flagged | S6_confirmed | S7_matched |
|---|---|---|---|---|---|---|
| 27/40 | 29/40 | 0/0 | 0/0 | 26/40 | 19/40 | 28/40 |

First failed stage: {'found': 28, 'S1_reached': 6, 'S2_triggered': 5, 'S5_flagged': 1}

## Confidence score

leave-one-app-out; n = 187, positives 161; average precision 0.9166, Brier 0.1837

Blind-check kappa: pending: the user's blind labels are empty
