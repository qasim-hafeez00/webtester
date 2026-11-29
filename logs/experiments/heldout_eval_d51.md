# Evaluation (15 faulty-app runs, 5 clean-app runs; conditions b0, b3v2, b4)

## prestashop / b0

| Metric | Value | 95% interval |
|---|---|---|
| Precision, per finding | 0% (0/29) | 0%-12% |
| Precision, per distinct issue | 0% (0/4) | 0%-60% |
| Findings per distinct issue | 7.25 | |
| Total recall per run | 0%, 0%, 0%, 0%, 0% | |
| Oracle-conditioned recall per run | 0%, 0%, 0%, 0%, 0% | |
| Faults found in any run | 0/15 | |

Recall funnel (passed / measured, fault x run):

| S1_reached | S2_triggered | S3_observed | S4_armed | S5_flagged | S6_confirmed | S7_matched |
|---|---|---|---|---|---|---|
| 10/20 | 23/75 | 0/0 | 0/0 | 0/0 | 0/0 | 0/75 |

First failed stage: {'S1_reached': 10, 'S7_matched': 23, 'S2_triggered': 42}

## prestashop / b3v2

| Metric | Value | 95% interval |
|---|---|---|
| Total recall per run | 0%, 0%, 0%, 0%, 0% | |
| Oracle-conditioned recall per run | 0%, 0%, 0%, 0%, 0% | |
| Faults found in any run | 0/15 | |

Recall funnel (passed / measured, fault x run):

| S1_reached | S2_triggered | S3_observed | S4_armed | S5_flagged | S6_confirmed | S7_matched |
|---|---|---|---|---|---|---|
| 9/20 | 11/75 | 0/0 | 0/0 | 0/0 | 0/0 | 0/75 |

First failed stage: {'S7_matched': 11, 'S2_triggered': 53, 'S1_reached': 11}

## prestashop / b4

| Metric | Value | 95% interval |
|---|---|---|
| Precision, per finding | 0% (0/65) | 0%-6% |
| Precision, per distinct issue | 0% (0/32) | 0%-11% |
| Precision, gate-confirmed | 0% (0/32) | 0%-11% |
| Precision, confirmed minus judge rejects | 0% (0/26) | 0%-13% |
| Findings per distinct issue | 2.03 | |
| Total recall per run | 0%, 0%, 0%, 0%, 0% | |
| Oracle-conditioned recall per run | 0%, 0%, 0%, 0%, 0% | |
| Faults found in any run | 0/15 | |
| Clean-app false alarms per run | 13.6 (68 in 5 runs) | 10.5609-17.2412 |
| Clean-app false alarms per 100 armed checks | 1.4055 | 1.0915-1.7819 |
| Gate recall loss | None | |

Recall funnel (passed / measured, fault x run):

| S1_reached | S2_triggered | S3_observed | S4_armed | S5_flagged | S6_confirmed | S7_matched |
|---|---|---|---|---|---|---|
| 8/20 | 9/75 | 0/0 | 0/0 | 0/0 | 0/0 | 0/75 |

First failed stage: {'S7_matched': 9, 'S2_triggered': 54, 'S1_reached': 12}

## Confidence score

in-sample (one app only); n = 94, positives 0; average precision 0.0, Brier 0.0006

Blind-check kappa: pending: the user's blind labels are empty
