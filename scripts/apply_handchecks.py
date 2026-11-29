"""D51 s7: relabel the held-out findings of the hand checks the AUTHOR has confirmed (docs/heldout_handchecks.md).
Run only after reproducing each check yourself; pass the confirmed ids. Findings of an unconfirmed check stay "fp".

    python scripts/apply_handchecks.py HC1 HC2 HC3 HC6 HC7 HC8 [--dry]

Each confirmed check's signature pattern (as in scripts/label_ps.py) gets its `new:` label in every PrestaShop
held-out and Crawljax run, with `by = "author-confirmed"` noted in the comment.
"""
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "logs/experiments/finding_labels.toml"
NEW = {  # check: (pattern on the signature, new label)
    "HC1": (r"\|R01\|/webtestpilot/[^|]*\|undefined", "new: PrestaShop's carrier wizard shows 'Current size: undefined' for the logo"),
    "HC2": (r"\|R17\|/webtestpilot/[^|]*\|blank\|name$", "new: PrestaShop's carrier wizard accepts a carrier name of only spaces"),
    "HC3": (r"\|R23m\|/webtestpilot/[^|]*\|wildcard\|%", "new: PrestaShop's back-office search treats '%' as a wildcard"),
    "HC6": (r"^page_error\|Cannot read properties of undefined \(reading <s>\)", "new: PrestaShop's Stats > Newsletter page throws a JS error"),
    "HC7": (r"\|R64\|/(men|women)/[^|]*\|tabpanel\|", "new: PrestaShop's product tabs keep aria-selected on the tab that was left"),
    "HC8": (r"\|R17\|/webtestpilot/[^|]*(id_attribute_group|conf&controller&token)[^|]*\|blank\|name_1",
            "new: PrestaShop's attribute group and value forms accept a name of only spaces"),
}


def main() -> None:
    dry = "--dry" in sys.argv
    ids = [a for a in sys.argv[1:] if a in NEW]
    text = P.read_text(encoding="utf-8")
    lines = text.split("\n")
    header = re.compile(r'^\["([^"]+)"\]\.\["?(.*?)"?\]$|^\["([^"]+)"\]\.(.*)$')
    changed = 0
    cur_run, cur_sig = None, None
    for i, line in enumerate(lines):
        if line.startswith("[") and "_prestashop_" in line:
            try:
                key = tomllib.loads(line + "\nx = 1")
                cur_run = next(iter(key))
                cur_sig = next(iter(key[cur_run]))
            except Exception:
                cur_run = cur_sig = None
            continue
        if line.startswith("[") or not line.startswith("label = ") or cur_sig is None:
            continue
        for hc in ids:
            rx, lab = NEW[hc]
            if re.search(rx, cur_sig) and line.startswith('label = "fp"'):
                lines[i] = f'label = "{lab}"  # {hc} reproduced by the author on the clean shop (D51 s7) | author-confirmed'
                changed += 1
    print(changed, "labels changed", "(dry)" if dry else "", "for", ", ".join(ids) or "nothing")
    if not dry and changed:
        P.write_text("\n".join(lines), encoding="utf-8")
        tomllib.loads(P.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
