"""D51 section 7 / ISSTA K8: the author's blind check of Claude's held-out labels.

    python scripts/blind_sample_heldout.py            # write the sample (never overwrites labels already filled)
    python scripts/blind_sample_heldout.py --rater2   # blank copy of the same 50 for the second rater (K8)
    python scripts/blind_sample_heldout.py --kappa    # Cohen's kappa: author vs Claude, rater 2 vs Claude, author vs rater 2

The sample is 50 findings of the valid held-out runs (heldout_eval_d51.json), stratified by condition and shop
(B0 faulty, B4 faulty, B4 clean; B3v2 has no findings), drawn with a fixed seed. Each entry shows what Claude saw
when labelling (message, page, the steps of its trail, gate status, which shop) and an empty `label`. The author
labels without opening finding_labels.toml. Kappa is computed on label categories (seeded fault id, new, env,
harness, fp) and on the exact label for fault ids.
"""
from __future__ import annotations

import json
import random
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "logs/experiments/heldout_eval_d51.json"
OUT = ROOT / "logs/experiments/label_check_heldout.toml"
OUT2 = ROOT / "logs/experiments/label_check_heldout_rater2.toml"  # second rater, same entries (docs/second_rater_guide.md)
OUT_CODEX = ROOT / "logs/experiments/label_check_heldout_codex.toml"  # extra LLM rater (Codex, I115), not a human
LABELS = ROOT / "logs/experiments/finding_labels.toml"
N, SEED = 50, 51


def _q(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def category(label: str) -> str:
    label = label.strip()
    for p in ("new", "env", "harness"):
        if label.startswith(p + ":") or label == p:
            return p
    return "fp" if label == "fp" else label.upper()  # a seeded fault id, e.g. PS01


def write() -> None:
    ev = json.loads(EVAL.read_text(encoding="utf-8"))
    strata: dict[str, list] = {}
    for r in ev["per_run"]:
        key = f"{r['condition']}-{'clean' if r['clean'] else 'faulty'}"
        for f in json.loads((ROOT / "runs" / r["run"] / "findings.json").read_text(encoding="utf-8")):
            strata.setdefault(key, []).append((r["run"], f, r["clean"]))
    strata = {k: v for k, v in strata.items() if v}
    rng = random.Random(SEED)
    per = {k: N // len(strata) for k in strata}
    for k in sorted(strata)[: N - sum(per.values())]:
        per[k] += 1
    have = tomllib.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    L = ["# Blind check of Claude's PrestaShop held-out labels (D51 s7, ISSTA K8).",
         "# Label each entry yourself WITHOUT opening finding_labels.toml or docs/heldout_handchecks.md.",
         "# Vocabulary: PS01..PS16 (apps/prestashop/faults/faults.toml; a fault label only if the finding would not have",
         "# happened without that fault), \"new: <what>\" (a real bug of the shop), \"env: <what>\" (caused by the test",
         "# deployment), \"harness: <what>\" (our tool misread the page), or \"fp\" (the app behaves as designed).",
         f"# {N} findings, stratified: " + ", ".join(f"{k} {per[k]}" for k in sorted(per)) + f"; seed {SEED}.",
         "# Then run: python scripts/blind_sample_heldout.py --kappa", ""]
    for k in sorted(strata):
        for run, f, clean in rng.sample(strata[k], min(per[k], len(strata[k]))):
            old = have.get(run, {}).get(f["sig"], {}).get("label", "")
            L.append(f"[{_q(run)}.{_q(f['sig'])}]")
            L.append(f"# {k} | shop: {'clean (no faults on)' if clean else 'faulty (all 16 faults on)'} | "
                     f"gate: {f.get('status')} | worker {f.get('worker')} step {f.get('first_step')}")
            L.append(f"# page: {f.get('page_url', '')}")
            L.append(f"# message: {_q(f.get('message', '')[:400])}")
            for t in (f.get("trail") or [])[-6:]:
                v = t.get("value")
                L.append(f"# step {t.get('step')}: {t.get('do')} {str(t.get('el', ''))[:110]}"
                         + (f" = {_q(str(v)[:80])}" if v not in (None, "") else ""))
            L.append(f"label = {_q(old)}")
            L.append("")
    OUT.write_text("\n".join(L), encoding="utf-8")
    tomllib.loads(OUT.read_text(encoding="utf-8"))
    print(f"wrote {OUT} ({sum(per.values())} entries)")


def _kappa(pairs: list[tuple[str, str]]) -> dict:
    a, b = [x for x, _ in pairs], [y for _, y in pairs]
    po = sum(x == y for x, y in pairs) / len(pairs)
    pe = sum((a.count(c) / len(a)) * (b.count(c) / len(b)) for c in set(a) | set(b))
    k = (po - pe) / (1 - pe) if pe < 1 else 1.0
    return {"n": len(pairs), "agreement": round(po, 4), "kappa": round(k, 4),
            "disagreements": [(x, y) for x, y in pairs if x != y]}


def _filled(path: Path) -> dict:
    if not path.exists():
        return {}
    d = tomllib.loads(path.read_text(encoding="utf-8"))
    return {(run, sig): category(v["label"]) for run, e in d.items() for sig, v in e.items()
            if str(v.get("label", "")).strip()}


def write_rater2() -> None:
    """Same entries as the author's sample, every label blank; never overwrites labels the second rater filled."""
    if OUT2.exists() and _filled(OUT2):
        print(f"{OUT2} already has labels; not overwritten")
        return
    lines = []
    for line in OUT.read_text(encoding="utf-8").split("\n"):
        if line.startswith("label = "):
            line = 'label = ""'
        lines.append(line)
    lines[0] = "# Second rater's blind labels of the PrestaShop held-out findings (ISSTA K8). Read docs/second_rater_guide.md."
    lines[1] = "# Label each entry yourself, without the other labels; one label per entry, exactly as in the guide."
    OUT2.write_text("\n".join(lines), encoding="utf-8")
    tomllib.loads(OUT2.read_text(encoding="utf-8"))
    print(f"wrote {OUT2}")


def kappa() -> None:
    ours = tomllib.loads(LABELS.read_text(encoding="utf-8"))
    claude = lambda run, sig: category(ours.get(run, {}).get(sig, {}).get("label", "fp"))
    author, rater2 = _filled(OUT), _filled(OUT2)
    out = {}
    if author:
        out["author_vs_claude"] = _kappa([(v, claude(*k)) for k, v in author.items()])
    if rater2:
        out["rater2_vs_claude"] = _kappa([(v, claude(*k)) for k, v in rater2.items()])
    both = [(author[k], rater2[k]) for k in author if k in rater2]
    if both:
        out["author_vs_rater2"] = _kappa(both)
    codex = _filled(OUT_CODEX)  # extra LLM rater (I115), reported separately, never as a human rater
    if codex:
        out["llm_codex_vs_claude"] = _kappa([(v, claude(*k)) for k, v in codex.items()])
        for name, d in (("author", author), ("rater2", rater2)):
            pairs = [(d[k], codex[k]) for k in d if k in codex]
            if pairs:
                out[f"{name}_vs_llm_codex"] = _kappa(pairs)
    print(json.dumps(out, indent=1) if out else "no labels filled yet")


if __name__ == "__main__":
    if "--kappa" in sys.argv:
        kappa()
    elif "--rater2" in sys.argv:
        write_rater2()
    else:
        write()
