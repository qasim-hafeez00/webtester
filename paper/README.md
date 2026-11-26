# ISSTA 2027 paper draft

**Status (27 Nov 2026): AI-written first draft, at the author's request ("I have to create a full ai version as well
of the paper, after that we will rewrite the whole thing").** Written by the assistant from the project's ledger,
logs and literature fact sheets. The author rewrites every section in their own words before submission.

## Disclosure
ISSTA requires a statement on the use of generative AI. This draft's prose, its structure and its bibliography
generator were produced by an AI assistant; the author's rewrite and the disclosure text are the author's. The course
(AI4015) forbids AI-written prose in course submissions: nothing here may be submitted to the course.

## Build
No LaTeX on the laptop: upload `paper/` to Overleaf (acmart is built in), or `latexmk -pdf main.tex` where TeX Live is
installed. `python paper/make_bib.py` regenerates `refs.bib` from `literature/papers.json` + `extra_refs.bib`.

## Sections

| File | Status |
|---|---|
| `sections/2_motivating.tex` | full draft (stable) |
| `sections/3_approach.tex` | full draft (stable); TODO overview figure, rule table, line counts |
| `sections/4_design.tex` | full draft (stable); TODO RQ wording after framing, Crawljax, second rater, subject sizes |
| `sections/8_related.tex` | full draft (stable) |
| `sections/7_threats.tex` | first pass; revise after results |
| `sections/data_availability.tex` | draft; TODO anonymous artifact URL |
| `sections/1_introduction.tex` | structure + stable opening; result paragraphs TODO |
| `sections/5_results.tex`, `6_discussion.tex`, `9_conclusion.tex`, abstract | stubs: written after the held-out runs |

## Rules for filling the TODOs
- Every number comes from `python -m webtester evaluate`, `logs/experiments/*_results.md` or `docs/paper_ledger.md`,
  never typed from memory.
- Entries in `extra_refs.bib` marked VERIFY/TODO must be checked against the publisher before submission
  (BACScan's title and authors are missing).
- 18 pages including appendices (acmsmall); references do not count.
