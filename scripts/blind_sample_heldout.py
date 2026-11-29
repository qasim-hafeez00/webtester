"""D51 section 7 / ISSTA K8: the author's blind check of Claude's held-out labels.

    python scripts/blind_sample_heldout.py            # write the sample (never overwrites labels already filled)
    python scripts/blind_sample_heldout.py --kappa    # Cohen's kappa between the author's labels and Claude's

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


def kappa() -> None:
    blind = tomllib.loads(OUT.read_text(encoding="utf-8"))
    ours = tomllib.loads(LABELS.read_text(encoding="utf-8"))
    pairs = [(category(v["label"]), category(ours.get(run, {}).get(sig, {}).get("label", "fp")))
             for run, d in blind.items() for sig, v in d.items() if str(v.get("label", "")).strip()]
    if not pairs:
        print("no labels filled yet")
        return
    a, b = [x for x, _ in pairs], [y for _, y in pairs]
    po = sum(x == y for x, y in pairs) / len(pairs)
    pe = sum((a.count(c) / len(a)) * (b.count(c) / len(b)) for c in set(a) | set(b))
    k = (po - pe) / (1 - pe) if pe < 1 else 1.0
    print(json.dumps({"n": len(pairs), "agreement": round(po, 4), "kappa": round(k, 4),
                      "disagreements": [(x, y) for x, y in pairs if x != y]}, indent=1))


if __name__ == "__main__":
    kappa() if "--kappa" in sys.argv else write()
