"""D65: label a Night 4 run's findings (D45 rule, by claude). Order: a signature already labelled anywhere
(finding_labels.toml, resweep_labels.toml) keeps that label; else the pattern rules below; else it is printed as
UNMATCHED for a reading by hand. Writes to logs/experiments/finding_labels.toml; a run's existing labels are kept.
Usage: python scripts/label_n4.py <run dir> [...] [--dry]"""
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "logs/experiments/finding_labels.toml"
PCT = "new: BookStack's search for '%' returns results that do not contain it (read as a wildcard)"
RULES = [  # (pattern on the signature, label, note); first match wins
    (r"\|R23m\|.*wildcard\|%", PCT, "known upstream"),
    (r"\|R63\|/books/\*/draft/\*\|5xx", "new: BookStack answers HTTP 500 for a draft address with a non-numeric id", "known upstream"),
    (r"\|R48c\|/[^|]*\|null-storage","new: Conduit shows a blank page when its stored values are 'null'", "known upstream (I93)"),
    (r"^console_error\|ERROR TypeError: Cannot read properties of undefined", "F02", "F02 throws in addTag"),
    (r"^console_error\|ERROR \{\}$", "U5", "U5"),
    (r"^http_5xx\|PUT /api/user\|500", "U1", "U1"),
    (r"\|I-submit\|/editor\|create\|", "F02", "F02: a tag with a space throws in addTag, so submit sends nothing"),
    (r"\|R07c\|/\|tab: your feed\|", "F08", "feed holds articles of accounts not followed"),
    (r"\|R16\|/article/\*\|long\|", "F01", "long comment -> 500"),
    (r"\|R17\|/article/\*\|blank\|", "U3", "U3"),
    (r"\|R11\|/\|page\|", "F09", "page 2 shows page 1"),
    (r"\|R19r\|", "F05", "favourite answer reports the old count (D63a)"),
    (r"\|I-filter\|/\|filter\|", "F10", "tag filter lists articles without the tag"),
    (r"\|I-delete\|/article/\*\|", "F06", "deleted comment still shown when the article is reopened"),
    (r"\|R03\|/search\?term\|", "BS08", "phantom search result"),
    (r"\|R04\|/search\?term\|", "BS08", "result count below the list"),
    (r"\|R02\|/books\|book\|/books/book-duplicate", "BS04", "phantom book card"),
    (r"\|R08\|/(books|shelves)/\*\|touched\|/(books|shelves)/[^/|]+\|", "BS10", "book/shelf age reads '2 days ago'"),
    (r"\|R08\|/books/\*/page/\*\|", "BS11", "page Details read '2 days ago'"),
    (r"\|R08\|/\|views\|/books/[^|]*/page/", "BS11", "page Details vs activity age"),
    (r"\|R18\|/books/\*/page/\*\|before-created", "BS11", "page Details older than its creation"),
    (r"\|R08\|/\|views\|/(shelves|books)/[^/|]+\|", "BS10", "book/shelf page reads '2 days ago', the dashboard the true age"),
    (r"\|R63\|/settings/(users|roles)/\*\|5xx\|",
     "new: BookStack answers HTTP 500 for a settings address with a non-numeric id (users, roles)", "500 instead of 404"),
    (r"\|R10\|/settings/users/\*\|", "fp", "the users list links each user to its edit page by design"),
    (r"\|R10\|/settings/roles\|cancel", "fp", "'Cancel' returns to the roles list by design"),
    (r"\|G2\|/\|recent activity\|", "fp", "an activity feed changes with every worker's action"),
    (r"\|I-submit\|/settings/roles/new\|create\|", "fp",
     "unverified: nothing sent on the new-role form (reproduced in bs5rep1); check by hand after Night 4"),
    (r"\|R23\|[^|]*\|recall\|", "fp", "unverified: seeded pages may lack a search index"),
    (r"\|R10\|/settings/roles/\*\|", "fp", "a role's link opens its Edit Role page by design (as the users list)"),
    (r"\|I-submit\|/settings/roles/\*\|edit\|", "fp",
     "unverified: nothing sent on the role edit form (same family as the new-role form); check by hand"),
    (r"\|R73\|[^|]*\|missing\|create\|", "fp",
     "unverified: R73 history ledger; no seeded fault removes activity entries (activity faults change timestamps only)"),
]


def known() -> dict:
    lk = {}
    for k, v in tomllib.loads((ROOT / "logs/experiments/v5dev/resweep_labels.toml").read_text(encoding="utf-8")).items():
        if isinstance(v, str):
            lk.setdefault(k.split("|", 1)[1], v)
    for d in tomllib.loads(P.read_text(encoding="utf-8")).values():
        for s, v in d.items():
            if isinstance(v, dict) and isinstance(v.get("label"), str):
                lk.setdefault(s, v["label"])
    return lk


def main() -> None:
    dry = "--dry" in sys.argv
    lk, have_all = known(), tomllib.loads(P.read_text(encoding="utf-8"))
    out = []
    for r in [Path(a) for a in sys.argv[1:] if a != "--dry"]:
        f = json.loads((r / "findings.json").read_text(encoding="utf-8"))
        f = f if isinstance(f, list) else f.get("findings", f)
        have = have_all.get(r.name, {})
        for x in f:
            s = x["sig"]
            if s in have:
                continue
            lab, note = (lk[s], "same signature labelled before") if s in lk else next(
                ((l, n) for rx, l, n in RULES if re.search(rx, s, re.S)), (None, ""))
            if lab is None:
                print(f"UNMATCHED {r.name} | {s[:100]} | {x['message'][:200]}".replace("\n", " "))
                continue
            out.append(f"[{json.dumps(r.name)}.{json.dumps(s, ensure_ascii=False)}]\nlabel = "
                       f"{json.dumps(lab, ensure_ascii=False)}  # {note} | Night 4\nby = \"claude\"\n")
    if not dry and out:
        with P.open("a", encoding="utf-8") as fh:
            fh.write("\n" + "\n".join(out))
        tomllib.loads(P.read_text(encoding="utf-8"))
    print(len(out), "labelled", "(dry)" if dry else "")


if __name__ == "__main__":
    main()
