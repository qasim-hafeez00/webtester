# Night 4 results: harness v5.0 vs v4 (development apps)

Generated 26 Nov 2026 from `finding_labels.toml` (D45 labels, by claude) and `run_notes.toml`. B4 only, N = 4 workers,
190k tokens, 30 min cap, all faults on; v5.0 = tag `v5.0` (a31885b) for all 10 runs (D65-D65d); v4 = Night 3
(540887e, D49). Both apps were tuned on (development numbers, D55); the held-out test is PrestaShop (D51).
Reachable faults: Conduit 8 (F03, F04 UI-unreachable), BookStack 13 (BS14-BS18 need benchmark literals).

| App | Version | n | Faults per run | Median | Union | Precision (non-fp / labelled) |
|---|---|---|---|---|---|---|
| Conduit | v4 | 5 | 5, 5, 5, 6, 4 | 5/8 | 6/8 (F01 F02 F06 F07 F09 F10) | 80/98 = 0.82 |
| Conduit | **v5.0** | 5 | 5, 5, 5, 6, 7 | 5/8 | **7/8** (F01 F02 F05 F06 F08 F09 F10) | **70/73 = 0.96** |
| BookStack | v4 | 5 | 3, 2, 2, 4, 2 | 2/13 | 5/13 (BS03-BS06 BS10) | 20/52 = 0.38 |
| BookStack | **v5.0** | 5 | 6, 6, 6, 8, 7 | **6/13** | **8/13** (BS04-BS11) | **91/114 = 0.80** |

Faults per run, v5.0 vs v4 (exact two-sided Mann-Whitney U, Vargha-Delaney A12; `webtester.stats`):
BookStack p = 0.0079, A12 = 1.00 (every v5.0 run above every v4 run); Conduit p = 0.48, A12 = 0.68 (ns).

Notes
- Conduit F07 found by v4 (Night 3) but not by v5.0; F05 and F08 found only by v5.0. BS03 found by v4 only.
- Precision here counts every labelled finding of the run (confirmed, unverified, rejected); unverified findings that
  match no fault are labelled fp. The lock check's precision (0.98 / 0.99, D64) is over gate-confirmed findings of the
  offline resweep, so the two are not the same measure.
- Invalid runs, re-run and kept in the registry: h5rep5 (3 Nov, key quota), bs5rep4 (3 Nov, I98), bs5rep5 (26 Nov, I98).
  I98 hit 2 of about 11 v5.0 BookStack runs; fixed in v5.0.1 before the held-out runs.
- bs5rep4 (26 Nov) ran partly beside other projects' containers (I99).
