# Evaluation (15 faulty-app runs, 5 clean-app runs; conditions b0, b3v2, b4)

## prestashop / b0

| Metric | Value | 95% interval |
|---|---|---|
| Precision, per finding | 17% (5/29) | 6%-36% |
| Precision, per distinct issue | 25% (1/4) | 1%-81% |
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
| Precision, per finding | 12% (8/65) | 5%-23% |
| Precision, per distinct issue | 12% (4/32) | 4%-29% |
| Precision, gate-confirmed | 9% (3/32) | 2%-25% |
| Precision, confirmed minus judge rejects | 12% (3/26) | 2%-30% |
| Findings per distinct issue | 2.03 | |
| Total recall per run | 0%, 0%, 0%, 0%, 0% | |
| Oracle-conditioned recall per run | 0%, 0%, 0%, 0%, 0% | |
| Faults found in any run | 0/15 | |
| Clean-app false alarms per run | 12.2 (61 in 5 runs) | 9.332-15.6714 |
| Clean-app false alarms per 100 armed checks | 1.2609 | 0.9645-1.6196 |
| Gate recall loss | None | |

Recall funnel (passed / measured, fault x run):

| S1_reached | S2_triggered | S3_observed | S4_armed | S5_flagged | S6_confirmed | S7_matched |
|---|---|---|---|---|---|---|
| 8/20 | 9/75 | 0/0 | 0/0 | 0/0 | 0/0 | 0/75 |

First failed stage: {'S7_matched': 9, 'S2_triggered': 54, 'S1_reached': 12}

## Confidence score

in-sample (one app only); n = 94, positives 13; average precision 0.976, Brier 0.0366

Blind-check kappa: pending: the user's blind labels are empty
