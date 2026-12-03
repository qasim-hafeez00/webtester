# ISSTA 2027 paper draft

**Status (2 Dec 2026): AI-written draft, rewritten in the register of the base paper (WebTestPilot, FSE'26) and
recent ISSTA papers, at the author's request.** Written by the assistant from the project's ledger, logs and
literature fact sheets. The author rewrites every section in their own words before submission. Nothing here may be
submitted to the course (AI4015 forbids AI-written prose).

## ISSTA 2027 rules (call read 2 Dec 2026, conf.researchr.org/track/issta-2027/issta-2027-research-papers)
- Deadlines (AoE): mandatory abstract **8 Jan 2027**, full paper **11 Jan 2027**; author response 22-25 Mar;
  initial notification 20 Apr; major revision 20 May; final notification 17 Jun; camera ready 22 Jul. HotCRP:
  issta2027.hotcrp.com.
- Format: `\documentclass[acmsmall,screen,review,anonymous]{acmart}`. **18 pages including appendices, excluding
  the Data Availability section and references.** Over the limit or off-template: desk reject.
- Double-anonymous: no names/affiliations, check PDF metadata, cite own work in the third person; anonymised
  artifact (anonymous.4open.science suggested).
- Data Availability section before the references (not counted).
- Generative AI: ACM authorship policy of 14 May 2026. AI used in the research (design, coding, analysis,
  labelling) must be described in the methods section (here: Sec. 4.6); AI used only for writing needs no
  disclosure. Fabricated or unverifiable references and prompt injection: desk reject.
- Categories: Research Paper (this one), Experience Paper, Replicability Study (the latter two need the category in
  the title). Research papers are judged on importance, originality, soundness, verifiability/transparency and
  presentation. Two reviewers first; two negatives = early reject.
- At most 7 submissions per author.

## Style followed
Modelled on WebTestPilot (FSE'26), "Are Autonomous Web Agents Good Testers?" (ISSTA'25), "Sifting the Noise"
(ISSTA'26) and "Understanding Automated Web GUI Testing" (2026): problem, existing work, gap, "to fill this gap",
findings list, contributions list, paper outline; RQ subsections each closed by an "Answer to RQn" box; testers named
(BFS-Crawl, LLM-Explore, WebTester) instead of internal ids (B0, B3v2, B4); no decision ids or log names in the text.

## Build
No LaTeX on the laptop: TeX Live in Docker (`texlive/texlive` image, `latexmk -pdf -outdir=_build main.tex`), or
upload `overleaf_upload.zip` to Overleaf. `python paper/make_bib.py` regenerates `refs.bib` from
`literature/papers.json` + `extra_refs.bib`.

## Open items
- `\todo` in Sec. 4.6: second human rater (guide and file in the artifact).
- `\todo` in Sec. 5.6: other maintainer responses; reports for P1-P6.
- `\todo` in Data Availability: anonymous artifact URL (author uploads `build/webtester-artifact.zip`).
- System name `\sys` (placeholder "WebTester") and title: author decides.
