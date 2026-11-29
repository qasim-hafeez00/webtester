"""K7 (D70): label the findings of Crawljax runs on the development apps (D45 rule, by claude). PrestaShop's
Crawljax runs use scripts/label_ps.py. Order: the rules below (Crawljax-specific causes); a signature already
labelled in a run of the same app (our testers' runs record the same implicit signals in the same signature form);
the development labeller's rules (label_n4.RULES); else UNMATCHED for a reading by hand.
Crawljax findings carry the proxy's first record instead of a message.

    python scripts/label_cj.py <run dir> [...] [--dry]
"""
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from label_n4 import RULES as N4_RULES  # noqa: E402

P = ROOT / "logs/experiments/finding_labels.toml"
RULES: list = [  # (app, pattern on the signature, label, note); first match wins; filled from the runs' evidence
    ("bookstack", r"^http_5xx\|GET /opensearch\.xml\|500$",
     "env: the benchmark image's PHP has short_open_tag on, so the '<?xml' line of BookStack's opensearch template is "
     "parsed as PHP and the description answers 500",
     "laravel.log: syntax error, unexpected identifier 'version' in misc/opensearch.blade.php; php short_open_tag = 1"),
    ("bookstack", r"^page_error\|unhandled rejection: Bad Gateway$",
     "harness: the baseline's proxy answered 502 itself (upstream connection error); no 5xx from the app was logged",
     "the proxy logs every app answer >= 500; none at that moment, so the 502 came from mitmproxy"),
]


def known(app: str) -> dict:
    lk = {}
    for run, d in tomllib.loads(P.read_text(encoding="utf-8")).items():
        if f"_{app}_" not in run:
            continue
        for s, v in d.items():
            if isinstance(v, dict) and isinstance(v.get("label"), str):
                lk.setdefault(s, v["label"])
    return lk


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    dry = "--dry" in sys.argv
    have_all = tomllib.loads(P.read_text(encoding="utf-8"))
    out, n = [], {}
    for r in [Path(a) for a in sys.argv[1:] if a != "--dry"]:
        app = r.name.split("_")[1]
        lk = known(app)
        have = have_all.get(r.name, {})
        for x in json.loads((r / "findings.json").read_text(encoding="utf-8")):
            s = x["sig"]
            if s in have:
                continue
            lab, note = next(((l, nt) for a, rx, l, nt in RULES if a == app and re.search(rx, s, re.S)), (None, ""))
            if lab is None and s in lk:
                lab, note = lk[s], f"same signature labelled in another {app} run"
            if lab is None:
                lab, note = next(((l, nt) for rx, l, nt in N4_RULES if re.search(rx, s, re.S)), (None, ""))
            if lab is None:
                first = x.get("first") or {}
                print(f"UNMATCHED {r.name} | {s[:110]} | {str(first.get('msg') or first.get('url', ''))[:200]}"
                      .replace("\n", " "))
                continue
            n[lab] = n.get(lab, 0) + 1
            out.append(f"[{json.dumps(r.name)}.{json.dumps(s, ensure_ascii=False)}]\nlabel = "
                       f"{json.dumps(lab, ensure_ascii=False)}  # {note} | Crawljax K7\nby = \"claude\"\n")
    if not dry and out:
        with P.open("a", encoding="utf-8") as fh:
            fh.write("\n" + "\n".join(out))
        tomllib.loads(P.read_text(encoding="utf-8"))
    print(len(out), "labelled", "(dry)" if dry else "", n)


if __name__ == "__main__":
    main()
