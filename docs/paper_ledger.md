# Paper ledger: every fact the paper will need, filed by section

**Notes for synthesis, not submission text.** The course runs a Turnitin AI-writing check, so all paper prose is written by the author. This file only collects verified facts, numbers, decisions and threats, each with its source, so nothing has to be reconstructed later. Update it whenever a decision, result or issue is logged. IDs: D = [logs/decisions.md](../logs/decisions.md), I = [logs/issues.md](../logs/issues.md), runs = [run_registry.md](../logs/experiments/run_registry.md).

Last updated: 2026-10-26 (after the BookStack held-out runs, `bsrep`).

---

## 1. Problem and gaps (Introduction)
- **Three gaps:** G1 parallel LLM explorers duplicate work, G2 agents report bugs that are not real, G3 spec-free testing has no semantic oracle (D2, plan section 3).
- **Evidence cited for each gap:** plan section 3. PinATA specificity ≤ 57% (ISSTA'25) for G2. WebTestPilot needs an NL spec per test (FSE'26) for G3. MAST: multi-agent gains are often small (NeurIPS'25), for the equal-budget rule.
- **Claimed:** measured, equal-budget evidence for each mechanism. **Not claimed:** first parallel web tester (MARG, ASE'24), hundreds of browsers, testing every input (plan section 1).

## 2. System (Approach)
- **Harness** (`src/webtester`):
  - Async Playwright Chromium, one isolated context per worker.
  - An observation of up to 80 interactive elements plus a text-free DOM skeleton, with identical siblings merged (Judge-style).
  - State ID = hash(route shape, skeleton) (D13).
  - Stateless prompts: the current page plus the last 10 steps, up to 6 actions per reply (D15).
  - Implicit oracles: HTTP 5xx, failed requests, uncaught JS errors, console errors. "Failed to load resource" lines are ignored (D14).
  - JSONL trace of every step, and all metrics are recomputed offline from it.
- **Model:** `gemini-3.5-flash-lite`, temperature 0.2, ≤ 800 output tokens, JSON mode, calls 6.5 s apart. Same model in every condition (D16, D20).
- **G1, shared frontier:**
  - v1 (D23): advisory `[done xN]` / `[taken]` marks plus a suggestion to the least-explored state. **No effect.**
  - v2 (D25): nav-bar elements (on ≥ half the states) are not counted as work; each worker owns a focus area (route, or sibling routes merged), reassigned when dry or after 15 steps; text fields are marked with the input classes already tried.
  - Advisory only: the LLM decides.
- **G3, inferred oracles** (D27): the explorer may add up to 2 executable checks per reply in the same LLM call. Checks: `shows` / `not_shows` (now, reload in a fresh tab, or another path), `count` (± delta), `changes` (no-op), `route`. Code checks them, not an LLM, so every violation can be replayed.
- **G2, evidence gate** (D28):
  - Runs after exploration, outside the exploration budget.
  - Minimal-suffix replay (1 step, then 4) from the worker's recorded steps, in a fresh context restored to the worker's session, with a DB reset before every replay.
  - k = 3 replays. Labels: confirmed 3/3, flaky 1–2, rejected 0, unverified (20-min cap).
  - An LLM judge gives a second opinion on reproduced oracle violations and never changes the label.
- **Harness v3** (D46, 25 Oct; final system for Conduit `h3rep` and BookStack): settle waits for in-flight requests; `active` controls marked, and no-op checks on them are inconclusive; field values count as page text on freshly loaded pages (not on `now` checks); a logged-out line in the prompt; checks prompt v3 (≤ 3 checks: effect, after reload, numbers; route checks only for requested navigation) plus an automatic after-reload twin for passed checks after a button click; gate `unverified` for findings no replay could run (a judge-context change was tried and dropped: no gain); implicit fault detection requires the fault's marker. D47 pre-registers whether the check changes stay for BookStack. Conduit = development app from here on.
- **Harness v4 pre-lock oracles** (D50): R13 access (an item page's Edit link refused while the same kind of edit address worked for this session; or Edit hidden while the address from the item's ids opens its filled form), R16 boundary input (5xx or page error when an accepted create form is re-submitted with empty, spaces-only or long/maxlength values; T1), R17 validation (empty name accepted; empty rejected but spaces accepted; T2), G2 reload invariance (fresh-tab reopen after a navigation; T2). Deterministic, no LLM tokens, probes in fresh tabs, capped per run.
- **v4 pre-lock false-alarm fixes** (D53, D54; from resweeps of recorded runs on the clean app, no LLM): count tokens standalone; R09 skips revisits across a login/logout and additions to event feeds; tab bars are navigation, not lists; R04 skips a list whose heading holds the count; delete checked in a fresh tab by count against the page right before the click, on the whole item card; wait for slow write responses; consistency findings keyed by signature (I45). Conduit clean false alarms, T1 per run: 1.60 (first D53 pass) → 1.40 (D53); R09 2.47 → 2.07; I-submit 1.40 → 0.40. After D54 (tabs, delete item): clean T1 per run Conduit 0.33, BookStack 0.60; I-delete clean 1.20 → 0.13 and faults-on 21 → 40. Resweep replays have no LLM pauses; one clean run replayed twice gave I-submit 7 vs 1 and missing elements 19 vs 10 (timing sensitivity of T2 rules in replay). Lock numbers (after D54 part 3, tabbed lists named by the selected tab): clean T1 per run Conduit 0.33, BookStack 0.60; Conduit clean per run R09 0.67, I-submit 0.07, R11 0.73, R17 1.73 (R17 = a real Conduit weakness, D45). **v4 locked 27 Oct at `540887e`.** Pilots (2 workers, 5 min): tokens per step Conduit b4 2,476 vs v3 2,172, b3v3 1,731 vs b3v2 1,714; BookStack b4 2,731 vs 2,740; states per page median 1-2; 2-6 travels per run without the LLM; Conduit b4 gate 15 candidates in 12.2 min.
- **v5 development resweep, BookStack** (D55; Night 3's 5 valid b4 bs4rep runs replayed with v4 (540887e) and v5 oracles, no LLM, labels by Claude under D45): faults per run v4 [2,2,3,3,4] vs v5 [5,6,6,7,7] (median 3 vs 6 of 13 reachable); precision on the faulty app 21/41 = 51% vs 56/59 = 95%; false alarms on the clean app 4.0 vs 0.6 per run. v5 clean false alarms: R08 after an edit that leaves the shown age unchanged (0.4/run), R09 heading read as an item (0.2/run). BookStack is a development app for v5 (fixtures and fixes derived from it).
- **Fault-family coverage (D56, `docs/fault_families.md`):** 62 web fault families merged from Marchetto, Ricca and Tonella (JWE 2009; 57 classes validated on 676 bugs from 68 apps, 74.4% web-specific; largest classes A1f1 browser incompatibility 49, A3f9 data exchanged among components 36, A6f4 extracting information from the database 26), Mesbah, van Deursen and Roest (TSE 2012, generic invariants), Vijayaraghavan and Kaner (2003, e-commerce, 45 categories), Genie (OOPSLA 2021), Ocariza et al. (ESEM 2013: 65% of JavaScript faults DOM-related), WebTestPilot classes. Harness status as of 28 Oct: 25 covered, 14 partial, 13 coverable without a spec, 2 need a spec, 8 out of scope. 19 of the 21 reachable development faults are in covered or partial families (BS12, BS13 not).
- **Fault families extended by workflow primitives (28 Oct, D56):** 106 families (25 covered, 19 partial, 50 coverable without a spec, 3 spec, 9 out) after adding 44 from app-type workflows (ledger, lifecycle, capacity, scheduling, hierarchy, aggregates, several users, files, settings, rich clients) and further sources: Segura et al. MET 2019 (query metamorphic relation patterns), Mai et al. ICST 2020 (22 security metamorphic relations: access control 7, authentication 6, data exposure 5, misconfiguration 3), Truelove et al. 2021 (20 game bug types), Riganelli et al. MSR 2019 (110 data-loss faults in 48 Android apps), MSR 2025 date/time bugs (151 bugs, time zones the largest factor), Xuan et al. (financial systems: internal interface 19.0%, algorithm 17.7%, logic 15.0%), El Hajj Chehade et al. S&P 2025 (access-control flaws on 7 of 100 sites), VA EHR safety analysis (100 investigations, 4 categories). 13 workflow primitives; over 13 app types (ratings by judgment) the most central are CRUD (9), identity (8), lifecycle, query, aggregates (7 each). Conduit and BookStack exercise 7 of the 13 primitives. CATTest: 40 of 102 apps are game (19), 3D (11) or SVG (10); bugs per category from its Table 5 only.
- **Fault families extended from reviewer chats (28 Oct, D57):** 163 families (25 covered, 19 partial, 108 coverable without a spec, 3 spec, 8 out); 57 added, 3 moved from out to coverable (EN1 browsers via replay in Firefox/WebKit, PR5 via DOM geometry, WF3 via in-app notifications and a local mail catcher). 14 check mechanisms (M10 environment replay, after SetDroid's setting-wise metamorphic fuzzing, ISSTA 2021: 1,074 setting defects in 180 apps, about 70.7% non-crash; M11 network fault injection; M12 payload vs page, after PBFDroid's model-vs-layout check, FSE 2023: 30 new bugs in 18 apps, 22 non-crashing; M13 declared constraints; M14 DOM geometry and media state). A new evidence kind, 'declared': the page's own constraints and stated thresholds. 16 app types x 16 primitives (P-REL, P-CTX, P-MEDIA added). Families sourced only from the reviewer chats are marked 'our analysis'.
- **v5 evaluation design (D58, `docs/v5_plan.md`):** recall reported oracle-conditioned and total; precision per distinct issue (rule x page template x entity kind) and per finding; a seven-stage recall funnel per seeded fault (reached, triggered, observed, armed, flagged, confirmed, matched); a check-outcome log in which an unexecuted check is never a pass; clean-app false alarms with a bound (rule of three); real historical faults and second-variant faults beside author-written ones; a rebranded-app control for LLM contamination; thresholds frozen before held-out runs. Evidence layer: network timeline with JSON bodies and transient messages (R57, R51), off unless `capture_evidence`.
- **v4 → v5 oracle resweep, development apps (D55, 28 Oct; same recorded Night 3 b4 runs, n = 5 per app, no LLM, labelled by the D45 rule):** BookStack faults per run [2,2,3,3,4] → [5,6,6,7,7] (median 3 → 6 of 13 reachable), precision 21/41 = 51% → 56/59 = 95%, clean-app false alarms 4.0 → 0.6 per run; Conduit [4,5,5,5,6] → [5,6,6,6,7] (median 5 → 6 of 8), precision 67/79 = 85% → 66/67 = 99%, clean-app false alarms 2.8 → 0.4 per run. The new follow-feed rule R07c finds F08 in 5 of 5 Conduit runs (missed by v4 and in every Night 3 run). Development numbers: the v5 rules were written with these runs in view.
- **Conditions** (D29, plan section 6):
  - B0 crawler, B1 one LLM worker, B2 N independent workers, B3 v1/v2 shared frontier, B3v2-local.
  - B4 = B3 v2 + G3 + G2.
  - Ablations: A-G1 `b4nog1`, A-G3 `b4nog3`. A-G2 is B4's raw candidates, paired.

- **Harness v5 as built (D60; not yet run on the apps, I59):**
  - 99 deterministic rules with tiers.
  - Every family marked covered, partial or coverable names a built rule (152 of 163; 11 spec or out).
  - New modules: `norms.py` (page norms, one page read per step), `crossview.py` (one item across views and steps, passive), `probes5.py` (fresh tab, no-session and second-account probes; at most one per step, capped per run), `envcheck.py` (R71 time zone, locale and phone-width replay, k = 2).
  - Every new rule starts at T2 (six at T3).
  - Execution modes are enforced in the browser's request router, not the prompt. Probes that strip constraints, double-submit or drop responses run only in `controlled` mode (our own deployments).
  - New condition B5 (worker roles). The app profile adds goal flows and never switches rules off.
  - Gate: T1 first, delta debugging, optional Firefox/WebKit replay (one-engine findings reported as engine-specific).
- **Harness v5 after the D61 audit (29 Oct; not yet run on the apps, I59):**
  - 140 deterministic rule ids with tiers (41 added in D61); every 'extension' or 'variant' a family row names maps to its own id (`families.EXTENSIONS`); tracker: 152 of 163 families built, 3 need a specification, 8 out of scope, 0 rules left.
  - Every rule counted as built has code that raises it (checked by a test).
  - New plan items: one profiled retry of a rejected form; seeding to page size + 1; role and active context in the state id; per-run coverage file; sitemap, feed, OpenAPI and GraphQL checks; local storage and IndexedDB as a model of the list; condition `b4annot` (LLM-annotated lists, cached); time-dependent findings replayed on the recorded clock; safety records (incidents, blocked requests, mode violations, cleanup share).
  - Evaluator: a block for each metric in v5 plan section 15.3; blocks without data report what they wait for.
  - Tests: full suite 242 passed, 4 skipped (the 4 need a live app). 14 defects found by the D61 tests and fixed (I61-I71, I73-I75).
- **Lock preparation (D62, 29 Oct):**
  - Every built rule has a faulty and a clean fixture case except 8 login and second-account checks (27 added); the new tests found 7 defects (I76-I82), among them a double-submit false alarm on any form whose submit sends two requests (I77) and passed effect checks not counted in the check log (I79).
  - Lock entry is computed (`scripts/lock_check.py`): per app recall >= the D55 v5 resweep, precision per finding >= 0.90, clean false alarms <= 0.5 per run; per rule a fixture test, armed check rows and labelled findings.
  - D55 v5 resweep against these criteria: BookStack fails on clean false alarms (0.6 per run; 0.4 without R09); Conduit passes (recall 7/8, precision 0.99, 0.4 per run).
  - Pilot resweep (D59 code plus D62 changes mid-run, 20 replays): with every v5 rule BookStack precision per finding 0.57 (71/125) and 10.8 clean false alarms per run, Conduit 0.53 (71/133) and 6.0; without the 16 rules under the 0.90 floor 0.97 (66/68) and 0.4, 0.99 (70/71) and 0.2; recall equal to the D55 resweep (BookStack 8/13, Conduit 7/8).
  - Of the pilot's clean-app false alarms, 10 rule causes were found and fixed (I83, I85-I93, I95), one is open (R30, I94). Typical causes: a page read while still loading, screen-reader-only text, controls scrolled out of a box, parts of one tag, the testers' own typed addresses, markdown rendering, menu entries read as items.
  - Real defects found on the unmodified apps by v5 rules (labels by the assistant, unconfirmed by the user): BookStack untranslated key `common.privacy_policy`, HTTP 500 for a draft address with a non-numeric id, search for '%' returning non-matching results; Conduit blank page with 'null' stored values, editor of a missing article answering 200 with an empty form, self-follow accepted.
  - Tests: full suite 254 passed, 4 skipped (the 4 need a live app).

## 3. Subjects and ground truth (Evaluation setup)
- **Conduit** (D8–D12, `apps/realworld/README.md`):
  - Express/Prisma backend with the AutoE2E-instrumented Angular frontend.
  - Deterministic seed and a ~1 s snapshot reset; workers worker01–16.
  - **10 seeded faults:** crash ×2, validation ×1, data ×5, authorization ×1, no-op UI ×1. Only F01 and F02 are visible to implicit oracles (D11).
  - Known upstream defects U1–U5 count as unseeded true positives.
- **BookStack 25.2.1** from the WebTestPilot benchmark (D31–D37, `apps/bookstack/README.md`):
  - 27 benchmark bug scripts = **18 distinct faults** (missing element ×4, data ×14). 13 are reachable by exploration, 5 need a spec literal.
  - Client-side DOM mutations, none of them a crash, so implicit oracles score 0 by construction.
  - Environment adaptations E1–E6 (D34) and injector adaptations A1–A5 (D33).
  - 30 files vendored byte-identical (`VENDORED.sha256`), CC BY 4.0 (I21).
- **Exposure vs detection** (D36, D38): for injected faults, the trace records when a fault *visibly* changed a worker's page (DOM before vs after its effect), separately from whether it was reported. Trigger-only firings (no visible change) are kept apart.
- **Labelling** (D30, D37): every finding of a B4-family run is labelled by hand (seeded id / U / new / fp). Solo author: a blind 20% re-label gives an intra-rater agreement figure (plan: two raters and κ).
- **Labelling changed (D45, 25 Oct):** labels were assigned by Claude from checked evidence (`by = "claude"`), rule: the defect without which the finding would not occur, else fp. The user re-labels a blind 20% (49 entries) and the paper reports Cohen's kappa user vs Claude. Must be stated as such in the paper. Unseeded defect list now U1–U6 (U6 = editing creates a new article, I37).

## 4. Metrics and statistics
- **Exploration:** unique abstract states, unique routes, duplicate-action rate (same state, element and input class), steps, tokens (`metrics.py`).
- **Faults:**
  - Seeded faults found: implicit rules over all candidates, plus labels.
  - Gate-confirmed only.
  - Exposed (BookStack).
- **Precision:** raw candidates, gate-confirmed, and confirmed minus judge rejects. Only for fully labelled runs.
- **Gate cost:** replays, minutes, judge tokens as a % of the run's tokens (KPI ≤ 25%).
- **Statistics** (D19): median [IQR], exact two-sided Mann-Whitney U, Vargha-Delaney Â12 (|Â12 − 0.5| ≥ 0.21 = large). n = 5 per condition.
- **Run validity** (D17, D20): healthy (no LLM failures, no stall > 60 s, stopped by its budget, gate finished when expected) and no harness bug. Invalid runs stay listed with their reason.

- **v5 evaluation definitions (D59, fixed before any v5 run; `src/webtester/evaluate.py`):**
  - Distinct issue = rule x page template (route shape) x entity kind (first path segment of a link in the finding's subject, else of its page); an issue is true when any of its findings is true; mixed issues counted.
  - Total recall = seeded faults found / reachable faults enabled (catalog `reachable`; Conduit F03, F04 unreachable, I34, I37). Oracle-conditioned recall: denominator = reachable faults in a covered, partial or coverable family (unmapped faults stay in it).
  - Clean-app false alarms per run, per 100 steps and per 100 armed checks (check-outcome log), with exact Garwood 95% intervals; 0 events gives the rule-of-three bound. Labels `harness:` (harness-caused) and real bugs on a clean app (U#, `new:`) are counted apart, never as app false alarms.
  - Proportions with Clopper-Pearson 95% intervals; F0.5 from distinct-issue precision and median total recall.
  - Recall funnel per fault and run: S1 reached (catalog `reach` rules, else visited fault routes), S2 triggered (exposure markers), S3 observed (not measured yet), S4 armed (a rule of the fault's families armed on its route, check log), S5 flagged, S6 gate-confirmed, S7 labelled with the fault; first failed stage.
  - Gate recall loss two ways: seeded faults found raw but not among confirmed findings; true findings not confirmed (the earlier ledger number).
  - Confidence score: logistic regression over rule prior (leave-one-out, no target leak), cues on the same entity, replay k/n, judge verdict, implicit kind, occurrences; fitted leave-one-app-out; average precision, Brier, reliability. Reported only, never used to filter.
  - Statistics: Holm-Bonferroni over the pre-registered primary family {faults found, precision per distinct issue, unique states}; all other metrics exploratory (unadjusted). Reason: with n = 5 vs 5 the smallest exact two-sided Mann-Whitney p is 2/252 = 0.0079, so Holm reaches 0.05 only for a family of at most 6.
- **Check-outcome log (D59, `checks.py`):** outcomes detected, exercised, unarmed (reason), suppressed (guard), capped (budget), unobservable, inconclusive; per worker, rule, route shape; `checks.jsonl` per run. Unexecuted checks never count as passes.

## 5. Budgets and fairness
- **Phase 1:** B0 vs B1 at equal wall-clock, 15 min (D18). B0 uses no tokens.
- **Phase 2:** an equal total token budget of 190k tokens shared by N = 4 workers, with a 30-min safety cap (D24).
- **G3 checks** ride in the same LLM call, so they cost exploration tokens. B4 gets fewer steps for the same budget, which is part of the measured cost.
- **The gate** runs outside the exploration budget, and its cost is reported separately.

## 6. Results so far
- **Phase 1** (`logs/experiments/phase1_results.md`, n = 5 each, 15 min, all faults on): B0 vs B1.

  | Metric | B0 | B1 | p |
  |---|---|---|---|
  | Faults found | 0 | 1 | 0.008 |
  | Routes | 14 | 8 | 0.016 |
  | States | 33 | 36 | 0.50 |
  | Duplicate actions | 46% | 47% | 0.31 |

  B1 found F02 in every valid run and F01 once.
- **G1** (`logs/experiments/phase2_g1_results.md`, n = 5 each, N = 4, 190k tokens):
  - B3 v1 = B2 on every exploration metric.
  - **B3 v2 vs B2:** states 38 vs 32 (p = 0.024, Â12 = 0.96), duplicates 37% vs 56% (p = 0.008), routes 10 vs 9 (ns), seeded faults 2 vs 1 (ns), steps 124 vs 139 (p = 0.008).
  - **B3 v2 vs B3 v1:** states 38 vs 31 (p = 0.008), routes 10 vs 8 (p = 0.048), duplicates 37% vs 51% (p = 0.008).
  - **KPI** (≥ 15% states, ≥ 30% fewer duplicates): met at N = 4 (+19%, −34%).
- **G2, G3:** built 15 Oct. Live pipeline test on Conduit (scripted LLM, 16 Oct): a failed check was replayed and confirmed 2/2 with a minimal trace of 1 step, judge answered, gate 0.14 min, about 4 s per replay including the ~1 s reset. No LLM runs yet.
- **BookStack verification** (16 Oct, `apps/bookstack/README.md`, D38, D39, I24, I27–I30):
  - `verify_faults.py` PASS on and off.
  - The B0 crawler (2 workers, 5 min) **visibly exposed exactly the 13 reachable faults** (BS01–BS13), with 0 findings. Implicit oracles detected 0/18 faults, confirming D32 empirically.
  - BS15 and BS18 triggered with no visible change (their spec literal was absent).
  - Reset 3.1–6.0 s.
- **G2/G3 + G1 ablation runs complete (24 Oct)**, n = 5 valid each, N = 4, 190k tokens, Conduit, all 10 faults on. Raw medians from the summaries only. Findings are not yet labelled by hand (D30, D37) and no tests have been run.

  | Median | B4 | A-G1 | B3v2-local |
  |---|---|---|---|
  | Steps | 98 | 113 | 116 |
  | States | 30 | 26 | 26 |
  | Routes | 10 | 8 | 8 |
  | Duplicate actions | 32% | 57% | 51% |
  | Seeded faults, candidates (per rep) | 2,1,1,2,2 | 1,1,1,0,1 | 0,1,1,2,1 |
  | Seeded faults, gate-confirmed (per rep) | 1,0,1,2,1 | 1,1,1,0,1 | no gate |
  | Candidates → confirmed (per rep) | 15→5, 10→7, 12→9, 10→6, 8→6 | 12→9, 13→9, 12→8, 11→4, 10→6 | – |

  - **Gate recall loss on seeded faults:** in B4 reps 1, 2 and 5 the gate rejected a true seeded-fault candidate (F01 twice, F02 once). The cause was a replay that did not reproduce. A-G1 lost none. The gate took 2.2–4.8 min per run.
  - Removing the shared frontier (A-G1) brings duplicates back to the B3v2-local level (57% vs 51%; B4 32%).
  - **Statistics (exploration, final):** `logs/experiments/phase2_g23_results.md`.
    - B4 vs A-G1: duplicates 32% vs 57%, routes 10 vs 8 (p = 0.008 each, Â12 large).
    - B3v2 vs B3v2-local: states 38 vs 26 (p = 0.024), duplicates 37% vs 51% (p = 0.016). So **sharing**, not partitioning, drives G1.
    - B4 vs B3v2: states 30 vs 38, steps 98 vs 124 (p = 0.008). G3's checks cost about 20% of the steps at equal tokens.
  - **Fault funnel (provisional, suggested labels):**
    - Of the 8 semantic faults, 4 were never reachable: F06/F08/F10 because the observation misses click-handler elements (I33), and F03 because the UI blocks it (I34).
    - Of the 4 reached, inferred checks found F07 (1 run) and F09 (4 runs, 2 confirmed). They missed F04 and F05 (reached in 8 and 6 runs) because no check exposing them was proposed.
  - **Gate v1 lost true F01 twice** because replays on a reset DB lack the worker's own account or articles (I32).

- **Harness v2 re-runs complete (25 Oct, `h2rep`):** B3v2, B4, A-G1, A-G3 × 5 valid runs (`logs/experiments/phase2_g23_results.md`, second section).
  - The observation fix (D43) works: F06, F08 and F10 fire in nearly every run (0 of 40 before). F04 never fires: it is UI-unreachable, because the editor creates a new article instead of updating (upstream U6, I37); F03 is UI-unreachable too (I34).
  - G1 inside B4 replicates on duplicates (28% vs 56%, p = 0.008) but not on states or routes.
  - The G3 ablation (A-G3 vs B4) gives 12 vs 2 findings (p = 0.008); the semantic share needs labels.
  - **Labelled (D45), harness v2:** B4 vs A-G3 true findings/run 5 vs 2 (p = 0.040, Â12 0.92), distinct defects 4 vs 2 (p = 0.048), semantic seeded faults (F05–F10) 1 vs 0 per run (p = 0.048), precision gate-confirmed 50% vs 100%. A-G1 vs B4: no labelled difference. Judge called all 4 F08 hits `wrong_expectation`. G3 failure funnel: F05 never got a `count` check, F06 got 33 'gone now' checks (UI hides it; only a reload check would expose it), F10 needs a check the language cannot express. Details: `phase2_g23_results.md`.
  - G3 still costs steps: B4 94 vs B3v2 115 (p = 0.008), states 26 vs 34 (p = 0.087).
  - Gate v2: real F01 confirmed once and lost once (cross-worker); two '/comments 500' candidates were not F01, by the exposure markers (I36).

- **Harness v3 runs complete (25 Oct, `h3rep`, D46; final system for Conduit, labelled with D45):** B3v2, B4, A-G1, A-G3 × 5 valid (`logs/experiments/phase2_g23_results.md`, v3 sections).
  - **G1:** duplicates B4 31% vs A-G1 60% (p = 0.008), routes 9 vs 7 (p = 0.048), states 28 vs 22 (ns). Duplicates replicate on v1, v2 and v3. Labelled: no difference in what is found (true findings 8 vs 11, p = 0.421).
  - **G3:** B4 vs A-G3 per run: true findings 8 vs 3 (p = 0.016), distinct defects 5 vs 3 (p = 0.016), seeded faults 3 vs 1 (p = 0.008), semantic seeded 2 vs 0 (p = 0.008, Â12 = 1.00). Over 5 runs B4 found F06, F07, F08, F09 (4 of 6 UI-reachable semantic faults); implicit-only found none.
  - **F06 caught by the after-reload twin** (gate-confirmed in 5/5 A-G1, 2/5 B4 runs; v2: 0). F05 still never gets a count check; F10 needs a relational check.
  - **G2:** B4 pooled precision raw 69% → gate-confirmed 74% → minus judge 81%; A-G1 65% → 78% → 92%. The judge discards 12 real confirmed B4 findings. 21% of B4's real findings end unverified/rejected (cross-worker data, races). Judge cost 1.2–1.8% of tokens.
  - **D47 met:** B4 v3 vs v2 semantic seeded faults per run 2 vs 1 (p = 0.008), confirmed false alarms 3 vs 4: v3 checks kept for BookStack.
  - **Unseeded defects found:** 3 race defects (follow/unfollow of a missing user, comment on and favorite of a deleted article: all 500 instead of 404), whitespace-only profile values, no email format check; plus U1, U2, U3, U5, U6.
  - **KPIs (plan §3):** met: G1 duplicates (−48%), G2 cost, G3 (67% across runs). Not met: G1 states (ns), G2 precision ≥ 0.90 (74%), G2 recall loss ≤ 10 points (21%).

- **BookStack held-out runs (26 Oct, `bsrep`, harness v3 frozen, nothing tuned; `logs/experiments/phase2_bookstack_results.md`):** B0, B3v2, B4 × 5 valid (N = 4, 190k tokens; LLM runs end on the token budget at 8–9.5 min, about 2,750 tokens per step).
  - **Injected faults found: 0 in every condition.** Exposed (fired) per run: B0 13 of 13 reachable, B3v2 10, B4 10. All "reached but not noticed".
  - **Coverage:** routes B0 13, B3v2 28, B4 25 (B0 vs B3v2 p = 0.008); duplicate actions 80% / 20% / 22%; states B3v2 46 vs B4 38 (p = 0.016).
  - **B4 findings:** 39 (8 per run), 7 `env` (no mail server: password reset 500, user invite fails; I42, D48), 32 fp, 0 app defects. Precision raw 18% → gated 19% → minus judge 55%. Gate: 37 confirmed, 2 rejected, 0 unverified (wrong expectations about deterministic behaviour replay perfectly). The judge flagged 25 of 30 confirmed false alarms and 1 of 5 judged true findings.
  - **False alarms:** 21 of 32 are route checks (Settings → /settings/features, 'New Page' → draft editor, ?search, model `*` not a wildcard (I41)); 12 text guesses (headings the form lacks, wording). Route checks are 41% of 288 checks despite prompt v3; no `count` check was proposed; 24 persistence twins, all passed.
  - **Why G3 found nothing:** B4's content checks test the effect of its own action; BookStack's faults are wrong content on arrival (missing favourite or recently-viewed item, phantom entries, timestamps), needing an expectation about what a page should already show. B4 took 50 steps from the dashboard while BS02 was showing, with 6 content checks, none about Recently Viewed. G3 does not replicate on the held-out app.

- **Harness v4 Night 3 (27–28 Oct, `h4rep` Conduit, `bs4rep` BookStack; v4 locked `540887e`; B3V3 implicit-only vs B4 full; N = 4, 190k tokens, n = 5 each; all 159 findings labelled by Claude, D45; `logs/experiments/phase2_v4_night3_results.md`):**
  - **Conduit:** seeded faults per run B4 5 vs B3V3 1 (p = 0.008, Â12 1.00); semantic (F05–F10) B4 3 per run [3,3,4,4,3] vs 0; across runs F06, F07, F09, F10 (4 of 6; v3: F06, F07, F08, F09, 2 per run). F05, F08 not found.
  - **BookStack:** injected faults per run B4 2 [3,2,2,4,2] vs B3V3 0 (p = 0.008); across runs BS05 5/5, BS06 5/5, BS03, BS04, BS10 1/5 each (5 of 18; v3 B4 0 of 18). BS03, BS04 found on 2nd arrivals the exposure markers did not count (I44, I49).
  - **Precision, B4 pooled raw / gate-confirmed / minus judge:** Conduit 82% (80/98) / 88% (78/89) / 89% (75/84) (v3: 69 / 74 / 81%); BookStack 38% (20/52) / 48% (19/40) / 49% (17/35) (v3: 18 / 19 / 55%, the v3 true findings all `env`). Confirmed false alarms per run: Conduit 2, BookStack 5.
  - **Gate:** recall loss (real findings not confirmed) Conduit 2.5% (v3 21%), BookStack 5%; judge ≤ 2% of tokens and drops 5 confirmed findings per app (3 and 2 real); gate time 7–23 min, over the 20-min cap in 5 of 10 runs.
  - **False alarms (50):** intent-object mismatch in I-create/I-edit 21 (login intents 14), list churn from other workers, activity rotation and renamed shelves 14, R02 probe of BookStack's hidden page-picker anchor 4, rule misreads 9, unreproduced settings submit 2. Login-intent I-create = 5 of 11 confirmed false alarms on Conduit, 9 of 21 on BookStack (post-hoc only: without it 93% and 61% gated).
  - **Per rule (B4):** I-filter 18/18, I-delete 18/18, R17 9/9, R16 5/5, R13 2/2 (Conduit); R03 10/10, R04 5/5, R08 2/2 (BookStack); I-create 1/18, R09 2/13, R02 1/6.
  - **KPIs:** G2 precision ≥ 0.90 not met (88%, 48%); G2 recall loss ≤ 10 points met (2.5%, 5%); G2 cost met; G3 ≥ 40% met on Conduit (67% across runs, 50% per run), not on BookStack (28% across runs, 11% per run).
  - **Exploration:** B4 89 vs 119 steps on Conduit and 68 vs 89 on BookStack (both p = 0.008), same token budget; duplicates 33% vs 41% on Conduit (p = 0.008), equal on BookStack.

### v5 evaluator on existing data (D59, 28 Oct; development numbers, not a v5 result)
- Live Night 3 runs (20 valid; per condition, never pooled):
  - Reproduces the earlier ledger values: Conduit b4 precision 82% raw (80/98), 88% gated (78/89), 89% judge-filtered (75/84); BookStack b4 38% (20/52), 48% (19/40), 49% (17/35); gate loss per true finding 2.5% and 5%; BookStack 5 of 13 faults across runs.
  - Precision per distinct issue: Conduit b4 68% (15/22, 95% CI 45-86%), BookStack b4 23% (6/26, 9-44%); findings per issue 4.45 and 2.0. Conduit b3v3 100% (2/2; implicit findings only).
  - Faults found, b4 vs b3v3, Holm over the primary family: Conduit A12 = 1.0, p = 0.0079, p_holm = 0.024; BookStack A12 = 1.0, p = 0.0079, p_holm = 0.016. Precision per distinct issue on Conduit favours b3v3 (A12 = 0, p_holm = 0.03).
  - Judge vs labels (confirmed findings with a verdict): Conduit 42/45 agree (93%); BookStack 4/10 (40%).
  - Confidence score, leave-one-app-out, 159 labelled findings: average precision 0.67, Brier 0.37; score bin 0.8-1.0 true 2/10, bin 0-0.2 true 37/52. Not calibrated across the two apps (I53).
- D55 v5 resweeps (10 faulty-app and 10 clean-app replays, `scripts/eval_v5dev.py`):
  - Precision per distinct issue: BookStack 13/14 (93%, CI 66-100%), Conduit 11/12 (92%, 62-100%); per finding 95% (86-99%) and 99% (92-100%).
  - Clean-app false alarms per run with exact 95% intervals: BookStack 0.6 (0.12-1.75), Conduit 0.4 (0.05-1.44).
  - Funnel, first failed stage over fault x run pairs: BookStack 65 pairs, 31 found; of 34 misses, S1 not reached 12, S2 not triggered 17, S5 not flagged 2, S7 flagged on the route but labelled otherwise 3. Conduit 40 pairs, 30 found; of 10 misses, S1 6, S2 2, S5 2. Reach and trigger account for 85% and 80% of the misses.
  - F0.5 (distinct-issue precision, median total recall): BookStack 0.77, Conduit 0.88.
- New rules R43, R64, R26 (D59): 0 findings on the 5 BookStack fixture pages (17 in-page anchors checked); not yet run on the apps (I54).

### v66 lock measurement (D64, 3 Nov; development numbers)
- Resweep v66 (hash b63ea788), excluded set D62a + R71: BookStack recall 8/13 (median 0.46), precision 90/92 = 0.98, clean FA 0.4/run; Conduit recall 8/8 (median 0.875), precision 77/78 = 0.99, clean FA 0.2/run.
- F05 is invisible in Conduit's UI (the frontend counts favourites locally); found only by comparing the app's JSON answer with the page (R19r, 7 findings, precision 1.0, 0 clean). Fact for the threats section: the catalog's oracle text ('count stays the same') does not match the frontend's behaviour.
- Live pilots D63 (5 min, 2 workers): Conduit 6/8 live; BookStack 4/13 (BS04, BS08, BS10, BS11); precision Conduit 18/19, BookStack 22/32 before the G2 view-history fix (7 of the 10 fp).

### Night 4: v5.0 live runs vs v4 (D65-D65d, 3 and 26 Nov; development numbers)
- B4, N = 4, 190k tokens, 30 min, all faults on; v5.0 (a31885b) for all 10 runs; v4 = Night 3. Table: `logs/experiments/night4_results.md`.
- Faults per run, median: Conduit 5/8 (v4 5/8), BookStack 6/13 (v4 2/13). Union: Conduit 7/8 (v4 6/8), BookStack 8/13 (v4 5/13).
- BookStack faults per run v5.0 vs v4: exact Mann-Whitney p = 0.0079, A12 = 1.00. Conduit: p = 0.48, A12 = 0.68 (ns).
- Precision over all labelled findings (incl. unverified): Conduit 0.96 (v4 0.82), BookStack 0.80 (v4 0.38).
- Lost to v5.0: F07 (Conduit) and BS03 (BookStack) were found by v4 runs, not by v5.0 runs.
- Validity: 3 invalid runs re-run (1 key quota, 2 worker crashes I98 = 2 of about 11 BookStack v5.0 runs). Threat: 23-day gap between the first 7 and the last 3 runs (same code, keys, budget); one run partly beside other containers (I99).

## 7. Run accounting (all runs, as of 24 Oct)
- **As of 28 Oct, 01:17:** Night 3 (harness v4): 24 attempts, 20 valid (Conduit 10, BookStack 10), 4 invalid (key 7 quota then Docker stop, no-start after Docker stop, key 9 quota, key 10 quota; I48). Keys 7, 9, _OLD (Conduit), 10, 5 (BookStack), recorded in each `config.json` (D41).
- **As of 26 Oct, 06:30:** BookStack `bsrep`: 17 runs with a summary, 15 valid, 2 invalid (1 crash at login I40, 1 quota on key 9); pilot `20261026-002235` (smoke). Keys 9 then 10 (D41).
- **As of 25 Oct, 22:40:** 125 runs with a summary. Harness v3 (`h3rep`): 25 with a summary, 20 valid, 5 invalid (3 quota, 1 primary-key 403/429, 1 stall), plus 4 attempts with no summary (process tree ended, I39). Harness v2 (`h2rep`): 20 valid, 3 invalid. Keys per run in each `config.json` (D41).
- **75 runs with a summary:** 40 valid, 4 pilots, 7 smoke, 24 invalid. The 24 Oct batch had 13 valid runs and 4 invalid (2 stalls, 1 × 403 I17, 1 × 429 on key 4), plus the 20 Oct Copilot-loop B4 rep 1 (stall). Two more attempts have no summary and are not counted: a cold-Docker crash before step 1 (I31) and a run killed by Modern Standby.

## 7a. Run accounting as of 16 Oct (kept for the record)
- **49 runs logged:** 25 valid (10 Phase 1, 15 G1), 3 pilots, 3 smoke, 18 invalid.
- **Why the 18 were invalid:**
  - 7: Google 403 "project denied access" during free-key rotation (I17).
  - 6: free-tier daily quota, 429 (I13, I18).
  - 2: network outages (I14).
  - 1: a single 61.7 s LLM call, stall rule (I15).
  - 2: early harness bugs (I7).
- **Every lost run was re-run with the same model** (D20). One sensitivity check (B1 rep6) showed that including the invalid run changes no conclusion.

## 8. Threats to validity (collect here, discuss in the paper)
- **Design on the test subject:** B3 v2 (D25) and the G3 prompt examples (D27) were designed by someone who knows Conduit's faults. Mitigation: BookStack faults written by others (D31). Do not tune on BookStack before its runs (I22).
- **Key rotation:** B2 rep 5, B3 v1 rep 5 and B3 v2 reps 1–5 ran with `key_fallback = true`. Same model, so comparable, but the 403 recurred (I17).
- **Several API keys in Phase 2 (D41):** the 24 Oct valid runs used the primary key (6 runs), key 4 (3) and key 5 (4). Same model and settings, and each `config.json` records `api_key_env`. Different Google projects could differ in latency (16 retries in one key-5 run), but not in model behaviour.
- **Observation coverage (I33):** the element extractor misses `<a>` without `href` and click-handler icons, so F06/F08/F10 were unreachable for every condition. This is a harness limit shared by all conditions, but it caps RQ3 recall.
- **Fault reachability (I34):** F03 cannot be triggered through the UI (form validation), so RQ3's denominator should be the UI-reachable semantic faults.
- **Gate state dependency (I32):** suffix replays on a reset DB cannot rebuild state the worker created earlier, which costs recall. Gate v2 adds a full-prefix window.
- **Unseeded 5xx not triaged:** non-reproducing 500/504s appeared in 24 Oct runs (PUT /api/user 504, POST /api/articles 504, GET /api/tags 500, DELETE follow 500, favorite 500). They are possibly load-related like I19/I20, and must be labelled before reporting precision.
- **Machine load:** 21 unrelated containers ran during B3 v2 reps 3–5. The runs were healthy, but there were 504s at the end of rep 4 (I19).
- **Single model, small N:** one cheap model (flash-lite), N = 4 only, n = 5, one laptop (4 cores, 16 GB).
- **Oracle expressiveness:** the single-page check language cannot express the relational consistency the base paper's oracles check (I22).
- **Benchmark fidelity:** client-side injected faults, not source faults; 5 of 18 are unreachable without the spec; the benchmark was revised after the paper (fact sheet 01). Two scripts cannot fire on the page their own test case is about in BookStack 25.2.1 (I27). Some effects need data a fresh worker lacks (I23).
- **Labelling:** a single labeller (D30).
- **Labels by the LLM-based assistant (D45):** risk of shared bias with the system's own LLM judgements; mitigated by evidence-based rules, the user's blind 20% check (kappa) and the label rule written down. F03 and F04 are UI-unreachable (I34, I37), so seeded-fault recall is over 8 faults.
- **Development on the test app (D46):** harness v3 was designed after seeing Conduit's labelled v2 results, so Conduit v3 numbers are development results. BookStack is the held-out test. Unseeded Conduit defects now U1–U7 (U6 edit creates a new article, I37; U7 settings form never loads saved values, I38).
- **State abstraction v0:** keeps `/profile/alice` and `/profile/bob` apart (I11). The same abstraction is used for every condition.
- **Judge reliability:** the LLM judge called all F08 hits and many F06 twins `wrong_expectation`; filtering by the judge raises precision but drops real findings (12 of 34 real confirmed B4 findings in v3). Report precision both with and without it.
- **Gate and parallel-only bugs:** race defects (another worker renamed or deleted the target seconds earlier) cannot be reproduced on a reset app; they end `unverified`/`rejected`. The gate under-reports exactly the bugs parallelism exposes.
- **Memory pressure on the run machine (I39):** 4 v3 attempts died with their process tree; re-run, never counted.
- **Unseeded real bugs found:**
  - U1 (PUT /api/user 500 on a username collision) and U5 (uncaught error on a missing article or profile).
  - A possible new one, I20 (tag `!@#$` → 504/500), not yet reproduced.

- **Held-out result (26 Oct):** G3 found 4 of 6 Conduit semantic faults across runs but 0 of 13 reachable BookStack faults. The two fault sets differ in kind (Conduit: an action's effect is wrong; BookStack, WebTestPilot's injected faults: displayed content is wrong on arrival), so the Conduit G3 result is specific to action-effect faults. BookStack faults are client-side DOM mutations (D32), not source faults.
- **Environment gaps found by the agents (BookStack):** no mail server (I42); route-shape comparison is literal (I41); slow first page after a reset (I40).
- **Pre-lock oracle limits (I44):** R16/R17 see one-step create forms only; R13 needs the worker's own edit page as evidence; probe tabs count as arrivals for BookStack's injector and their markers are not counted as exposures; mutation copies add items that other workers see. Related work for these rules: BACScan (CCS'25), InputBlaster (ICSE'24), Genie (OOPSLA'21).

- **BookStack is a development app for v4 (D53, D54):** v4's false-alarm fixes were derived from BookStack resweeps, so Night 3 BookStack numbers are not held-out numbers; PrestaShop (D51) is the held-out test.
- **Browser and non-functional families out of scope (D56):** the largest class in Marchetto et al.'s taxonomy (browser incompatibility, 49 of 676 bugs) and the protocol, performance, hosting and visual-layout families are not tested (Chromium only, functional oracles only). Synthetic family-benchmark faults are written by the authors and are easier than real ones.
- **Family list partly shaped by LLM reviewer chats (D57):** 57 of 163 families came from a check of our table by ChatGPT and Claude; their cited papers were verified before use, and families backed only by the chats are marked 'our analysis'. EN1 (browser incompatibility) is now coverable by design (replay in Firefox/WebKit) but stays untested until R71 is built; until then the D56 threat stands.
- **LLM contamination (D58):** the development and held-out apps are public, so the LLM explorer may know how they should behave (spec leakage), and reviewer chats could recall published bug lists; a rebranded BookStack control run is planned, and PrestaShop's and CATTest's fault lists stay unread.
- **v4 false-alarm families left in the locked harness (I49):** I-create/I-edit compare the model's intent name, not the typed value (login intents, description names); R02 probes hidden anchors; R11 treats a numeric button as a page control. Not fixed: fixing them after seeing Night 3 would be tuning on test data.
- **Exposure markers undercount reach on BookStack (I44, I49):** faults that fire on a page's 2nd arrival (BS03, BS04) were found by B4 but not marked as exposed.
- **Holm at n = 5 (D59):** a correction over every metric could never reach 0.05 (best adjusted p 0.13 over 16 metrics), so the primary family is limited to three metrics fixed before the v5 runs; all other comparisons are exploratory.
- **Distinct-issue definition (D59):** the key (rule, page template, entity kind) is a heuristic; two real defects on one template under one rule count as one issue, and one defect seen by two rules counts as two. Reported with the per-finding number and the mixed-issue count.
- **Confidence score does not transfer between apps (I53):** a rule's precision depends on the app; calibration needs more apps (clean corpus, held-out).
- **Funnel S1 and S2 are approximations:** S1 uses catalog `reach` rules (Conduit) or the fault's routes (BookStack); S2 needs exposure markers, missing for Conduit's server-side faults (O-6). S3 is not measured.
- **Lock measurement on frozen code (D62):** the D59 resweep ran while rule code changed (R33, R49, check-log rows), so it is reported as a pilot; lock numbers come only from the second resweep on the committed candidate.
- **v5.0 candidate, final resweep (D62, 30 Oct):** final resweep v62 (30 Oct 01:30, code hash b1b3c3ab, 20 replays, 4 new signatures labelled): with every rule BookStack precision per finding 0.96 (91/95) and 0.8 clean false alarms per run, Conduit 0.65 (65/100) and 5.2; with R02h, R02m, R09, R09d, R12c, R21b, R30, R50m, R65 and R68t left out, BookStack 0.98 (90/92) and 0.4, Conduit 0.97 (65/67) and 0.2, recall equal to the D55 resweep (BookStack 8/13: BS04-BS11; Conduit 7/8: F01, F02, F06-F10); both apps meet the three lock criteria. Keeping R09 (a v4 rule) leaves BookStack at 0.6 per run. The left-out rules stay built and are re-measured for v5.1.
- **v5.0 lock measurement on the code to be committed (D62b):** v63 resweep (30 Oct 04:06, code hash 2964342f, 20 replays, no new signatures): with every rule BookStack precision per finding 0.96 (91/95) and 0.8 clean false alarms per run, Conduit 0.68 (71/105) and 5.4; with the D62a set left out BookStack 0.98 (90/92) and 0.4, Conduit 0.99 (71/72) and 0.2; recall 8/13 and 7/8 as in the D55 resweep. Both apps meet the three criteria. Tests: full suite 255 passed, 4 skipped (the 4 need a live app). Left-out rules keep running and are withheld from the report (`exclude_rules`), so the locked version explores and probes exactly as measured.
- **Real defects found by v5 rules on the unmodified apps (labels by the assistant, to be confirmed):** BookStack: skip link without target on guest and chapter pages (R43), untranslated key `common.privacy_policy` (R01x), HTTP 500 for a non-numeric draft id (R63), search for '%' returning non-matching results (R23m). Conduit: blank page with 'null' stored values (R48c), editor of a missing article answering 200 (R63), self-follow accepted (R68).
- **Labelling threat (D62):** the assistant labelled the 171 resweep signatures; unverified ones were labelled fp (counted against precision and false alarms); one group (R43, 22 signatures) was first labelled fp and corrected after a live check as a guest.
- **Rules built without app runs (D60, D61, I59):** after D61, 103 rule ids are untried on the apps (62 from D60, 41 from D61); every D61 id has a faulty and a clean test case except seven login and second-account probes (R24, R24b, R28, R46, R46w, R66, R67). D60 note: 62 rules exist that have not run on any app. 43 have faulty and clean fixture or served-app tests, 19 have none. Fixture tests found 8 bugs, so untested rules likely hold more. No rule counts before the v5 plan 12.2 entry rule.
- **Exploration changed with v5 (I60):** element ranking, dialogs, pop-ups, seeding, deferral, discovery and the profile change what agents do. v5 numbers are compared with v4 only through the switches or the ablations.
- **Severities set by the assistant (E8):** the per-fault severity is a judgment (data, function, display), to be checked with the labels.
- **Storage-only effects (I73):** R29 and R29k treat a change of local storage or IndexedDB as an effect, so a dead control on an app that writes storage on every click is missed.
- **Labels set by the assistant (I72, E8):** app types, primitives and frameworks in the dev configs, and the per-fault severities, are the assistant's; profile accuracy and per-type recall use them as truth until the user checks them.
- **Extraction is imperfect (I57):** on 3 labelled synthetic pages, list items are found with 78% precision and 64% recall. Every rule inherits this.

- Live-only rules are not covered by a resweep lock: R71 (environment replays) has no rows in the v63 lock measurement and gave 22 of 68 findings in the four v5 live pilots (30 Oct), 16 judged wrong_expectation (I96).

## 9. Artifact
- **Repo layout:** `src/webtester` (harness), `apps/realworld`, `apps/bookstack`, `configs/`, `scripts/run_batch.py`, `tests/` (offline and live), `logs/` (progress, decisions, issues, registry, notes, labels).
- **Commands to reproduce:** [docs/phase2_runbook.md](phase2_runbook.md).
- **Not yet done:** the git history has no commits yet (as of 16 Oct). Commit before submission.

### PrestaShop held-out (D51, 27-29 Nov; v5.0.1; `logs/experiments/heldout_eval_d51.md`, D73)
- Runs: B0, B3v2, B4 x 5 valid on the faulty shop (all faults on), B4 x 5 on the clean shop; N = 4, 190k tokens, 30 min. Invalid and re-run: B0 rep 4 x 4 (I101-I105), B4 clean rep 5 x 1 (key quota). Key switch 9 -> 10 for the last run (D72).
- Faults found: 0 of 15 reachable, every condition, every run. H1, H2, H3, H4 not met; H5 not evaluable.
- Fault triggered (fault x run, of 80 incl. unreachable PS02): B0 23, B3v2 11, B4 9; matched by a finding 0.
- B4 precision: 0/65 findings, 0/32 distinct issues, 0/32 gate-confirmed.
- B4 clean shop: 68 findings in 5 runs = 13.6 per run (95% 10.6-17.2), limit 1.0. Largest causes: R05 on fuzzy search (PS_SEARCH_FUZZY = 1), R01x demo Lorem ipsum.
- Exploration medians: steps B0 573, B3v2 56, B4 57; unique states 111, 21, 25; routes 3, 7, 10. B0 vs B4 states A12 1.0 p_holm 0.024.
- PS01 relabelled (I109): R22 fired with the same signature on the clean shop; it matches the whole product card text, so it reports a cart item missing whether or not it is there.
- New-bug candidates pending hand check: HC1-HC8 (`docs/heldout_handchecks.md`); HC5 likely by design (State reset by a Country change).
- Held-out real-defect candidates, reproduced by script on the fault-free shop 30 Nov (author to confirm; `docs/heldout_handchecks.md`): back-office search treats `%` as a wildcard (46 of 46 entities; `Customer.php` LIKE without `%` escaping), carrier wizard accepts a name of only spaces, carrier wizard shows 'Current size: undefined', Stats > Newsletter JS error, product tabs keep aria-selected on the tab left. HC4 (dashboard spinners) is the harness's origin sandbox. HC5, HC8 pending.
- Crawljax PrestaShop rep 1 (30 Nov): 30.0 min, 570 states, PS10 and PS11 triggered, 0 faults found, 1 finding (transient 500 on a nested login address, not reproduced).
- Crawljax baseline complete (K7, D70-D70d, 30 Nov; `logs/experiments/crawljax_results.md`): 5 valid runs per app, 0 seeded faults found on any app. PrestaShop 0/15 (states 464-799, PS10 PS11 triggered every run, 7 findings all fp); BookStack 0/13 vs B4 6-8 per run (p = 0.008, A12 0.00), median 8 faults triggered, 7 findings (5 env: opensearch 500 from short_open_tag in the benchmark image; 2 harness: proxy 502); Conduit 0/8 vs B4 5-7 (p = 0.008), crawl exhausted in 1-2 min (17-31 states). BookStack needed D70c (DOM serializer vs `option:` attributes) and D70d (CSP nonce for injected scripts).
- Hand checks scripted on the clean shop (30 Nov 04:02): HC1, HC2, HC3, HC6, HC7, HC8 reproduced (author to confirm); HC5 by design; HC4 inconclusive; HC9, HC10 not reproduced. If all six confirmed: B4 precision per distinct issue 4/32, clean false alarms 12.2/run; no H verdict changes.
- Funnel, first failed stage per fault-run, B4 (30 Nov; `scripts/funnel_figure.py`): Conduit Night 4 v5.0 not triggered 11, triggered not caught 1, found 28 (n = 40); BookStack 20 / 12 / 33 (n = 65); PrestaShop held-out 66 / 9 / 0 (n = 75).
- Subject size (30 Nov; `scripts/count_loc.py`, non-blank first-party PHP/JS/TS/template/style lines, no dependencies, tests, built assets, translations): Conduit 3.7k (with our fault switches), BookStack 25.2.1 95k, PrestaShop 8.2.8 936k (with bundled modules). WebTestPilot reports 2.2M LOC for PrestaShop (all files).
- WebTestPilot (FSE'26) reports step-level bug-detection precision 0.96 / recall 0.96 over its 4 apps, given one NL requirement per bug; not run by us (D74).
- Hand checks confirmed by the author 30 Nov (D76): P1-P6 count as new defects (13 in total: C1-C4, B1-B3, P1-P6; 7 reported). Held-out B4 final: precision per finding 8/65 = 0.12, per distinct issue 4/32 = 0.12, gate-confirmed 3/32; clean false alarms 12.4/run (62 in 5; 95% CI 9.5-15.9), 7.4/run gate-confirmed; the gate confirmed 4 of 14 real-defect findings and 67 of 125 false alarms (fp + harness). B0 found 5 findings of real defects (P4 JS error). Faults found 0/15 unchanged.
- Maintainer response (2 Dec 2026, Codeberg API): BookStack B2 (#6272) acknowledged and fixed upstream by the maintainer, commit `26fb1660e5` (1 Dec 2026; page and user controllers take string params and convert them, with tests), milestone "Next Feature Release", issue closed 1 Dec. B1 (#6271), B3 (#6273) open without reply. Count: 13 new defects, 7 reported, 1 acknowledged + fixed (K3 target: >= 2 acknowledged).
- Codex (LLM) as an extra rater on the 50 blind entries (D75): kappa 0.05 (46% agreement) with the assistant's labels before the hand checks were applied, 0.21 after; not a human rater.
