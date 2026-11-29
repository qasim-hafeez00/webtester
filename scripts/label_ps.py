"""D51 section 7: label a PrestaShop held-out run's findings (D45 rule, by claude). Same procedure as label_n4.py:
a signature already labelled in another held-out run keeps that label; else the pattern rules below; else it is
printed as UNMATCHED for a reading by hand. Rules were written from the evidence of the runs (trail, gate attempts,
app log, shop settings), never by changing a harness rule (no rule or threshold changes on held-out data, D51 s5).
New-bug candidates are labelled "fp" with "hand check pending" until reproduced by hand on the clean shop
(D51 s7: new bugs are reproduced by hand before they are counted); the hand checks are listed in
docs/heldout_handchecks.md and re-label the signature when they succeed.
Usage: python scripts/label_ps.py <run dir> [...] [--dry]"""
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "logs/experiments/finding_labels.toml"
HAND = "fp"  # until the hand check (docs/heldout_handchecks.md)
RULES = [  # (pattern on the signature, label, note); first match wins
    # --- seeded faults
    # I109: R22 fires on this card text whether or not PS01 removed the line (clean shop psclean5), so not PS01 (D45)
    (r"\|R22\|/cart\?action\|missing\|-<n>% new search", "harness: R22 takes the whole product card (flags, prices) as the item name; the cart shows only the name, so R22 reports it missing even when the line is there",
     "the same signature fired on the clean shop (b4 psclean5, cart badge 1, gate 3/3)"),
    # --- by design (verified from the run evidence or the shop's settings)
    (r"\|R05\|[^|]*\|phantom$", "fp",
     "PS_SEARCH_FUZZY = 1 in the benchmark shop: fuzzy search returns near matches for a made-up word by design"),
    (r"\|I-filter\|/search\?controller&s\|search\|", "fp",
     "PS_SEARCH_FUZZY = 1: fuzzy search lists near matches that do not contain the query, by design"),
    (r"\|R64\|/(men|women)/[^|]*\|tabpanel\|", HAND,
     "hand check pending (HC7): product page tab reported selected with its panel hidden after another tab is clicked"),
    (r"\|R01x\|[^|]*\|placeholder\|lorem ipsum", "fp",
     "the benchmark's demo content (slider, custom text block) is Lorem ipsum: seeded content, not a template leak"),
    (r"\|R61\|/\|typeahead\|", "fp",
     "the text read as suggestions is the home page slider and custom text block, not the search dropdown"),
    (r"\|R20d\|[^|]*\|price$", "fp",
     "the product is on sale (-20%): structured data gives the sale price, the page shows both; the struck-out "
     "regular price was read (23.90 x 0.8 = 19.12, 35.90 x 0.8 = 28.72)"),
    (r"\|R10\|/search\?controller&order&s\|relevance", "fp", "the 'Relevance' sort link opens the search results by design"),
    (r"\|R62\|/search\?controller&s\|replay\|", "fp",
     "unverified (gate time limit): order of fuzzy search results across loads; no fault touches search order"),
    (r"\|R17\|/(men|women)/[^|]*\|empty\|quantity", "fp",
     "the product page's Quantity field is a count, not a name; an empty value is not an item without a name"),
    (r"\|I-create\|[^|]*\|[^|]*@[^|]*$", "fp",
     "an e-mail typed into the newsletter or guest-checkout form is not shown on the page by design"),
    (r"\|I-create\|/webtestpilot/[^|]*\|(carrier x9|express z9)$", "fp",
     "the carrier wizard is multi-step: the carrier exists only after its last step, which the worker did not reach"),
    (r"\|I-submit\|/(men|women)/[^|]*\|create\|$", "fp",
     "quantity -5 is below the field's minimum (1): sending nothing is correct"),
    (r"\|R64\|/order\|tabpanel\|order as a guest", "fp",
     "unverified (gate time limit): checkout tab panel; logged-in buyer, by design likely"),
    (r"\|R10\|/(address|identity)\|[^|]*(add first address|information)$", "fp",
     "'Add first address' opens 'New address', 'Information' opens 'Your personal information': same page, other words"),
    (r"\|R40\|/\|child\|/password-recovery$", "fp",
     "the breadcrumb's 'Home' is the site root, not a listing that must link every page"),
    (r"\|R23\|/(men|women)/[^|]*\|recall\|/(\*|webtestpilot/)", "fp",
     "the item ('Forecast 2026', 'Orders') was shown in the back office; the shop's catalogue search does not cover it"),
    (r"\|G2\|/webtestpilot/[^|]*id_attribute_group[^|]*\|[^|]*\|\+testattr", "fp",
     "'TestAttr01' is a value a worker typed (probe value): another worker created it between the two loads"),
    (r"\|R21s\|/address\|choice\|state", HAND,
     "hand check pending (HC5): address form State reads 'Please choose' after saving 'New York' (as on /order)"),
    (r"\|R17\|/webtestpilot/[^|]*(id_attribute_group|conf&controller&token)[^|]*\|blank\|name_1", HAND,
     "hand check pending (HC8): attribute group / value form accepts a name of only spaces"),
    (r"\|I-create\|/address\|home z1$", "fp",
     "the worker chose State before Country; choosing the Country re-renders the form and resets State, so the save "
     "was refused (State required) and no address was created (cause of HC5, hand check pending)"),
    (r"\|R29\|/webtestpilot/[^|]*\|dead\|send reset link$", "fp",
     "unverified (gate time limit): back-office 'Send reset link'; not reproduced"),
    # --- environment or harness
    (r"^console_error\|Error loading (new contributors|top companies|contributors data): TypeError: Failed to fetch",
     "harness: ps_distributionapiclient fetches from an outside origin, which the harness's origin sandbox blocks",
     "off-origin request aborted by browser._route"),
    (r"\|R10\|/webtestpilot/[^|]*attribute[^|]*\|size$",
     "harness: R10 gave the click on 'Add new attribute' / 'Add new value' the text of another link ('Size')",
     "the trail's clicked element is the 'Add new ...' link, whose page title matches it"),
    (r"\|R20\|/stationery/[^|]*\|name\|/<n>-paper_type-ruled$",
     "harness: R20 keyed two notebooks by their shared variant fragment ('/<n>-paper_type-ruled'), so two products "
     "were read as one", "the click was on 'Brown Bear Notebook' itself; 'Mountain Fox Notebook' is another product"),
    (r"^request_failed\|.*", "fp", "net::ERR_NETWORK_CHANGED: the host's network changed, not the app"),
    (r"^console_error\|(GraphQL execution errors for query (<s>|'lists')|u)$", "fp",
     "blockwishlist's client query cut off when the crawler leaves the page; no failed request in the app log"),
    (r"^http_5xx\|GET /login\|500$", "fp",
     "not reproduced: the same nested /login?back= address (8 levels, 666 chars) and depths 1-9 answer 200 (checked "
     "30 Nov, curl); transient, during the crawl's concurrent logins (Crawljax K7)"),
    (r"^http_5xx\|", "fp",
     "transient app-wide outage: 11 requests on 7 endpoints (shop and back office) got the same 2,694-byte error page "
     "within 11 s (21:37:39-50 UTC), 200 before and after; cause not found (host memory pressure, I102 period)"),
    # --- new-bug candidates, hand check pending (docs/heldout_handchecks.md)
    (r"""^console_error\|Unexpected token '<', "<html>\s*<he"\.\.\. is not valid JSON$""", HAND,
     "hand check pending (HC9): on the home page a request expecting JSON got an HTML page (Crawljax)"),
    (r"^page_error\|Uncaught TypeError: Cannot read properties of undefined \(reading 'label'\)$", HAND,
     "hand check pending (HC10): JS error on the login page reached through nested back= links (Crawljax)"),
    (r"\|R01\|/webtestpilot/[^|]*\|undefined", HAND,
     "hand check pending (HC1): carrier wizard shows 'Current size: undefined' under the logo upload"),
    (r"\|R17\|/webtestpilot/[^|]*\|blank\|name", HAND,
     "hand check pending (HC2): carrier wizard accepts a name of only spaces"),
    (r"\|R23m\|/webtestpilot/[^|]*\|wildcard\|%", HAND,
     "hand check pending (HC3): back-office search for '%' returns unrelated results"),
    (r"\|R54\|/webtestpilot/[^|]*\|spinner\|", HAND,
     "hand check pending (HC4): dashboard widget loading indicator stays (may be the blocked outside fetch)"),
    (r"\|R21s\|/order\|choice\|state", HAND,
     "hand check pending (HC5): checkout address State reads 'Please choose' after saving 'Illinois'"),
    (r"^page_error\|Cannot read properties of undefined \(reading <s>\)", HAND,
     "hand check pending (HC6): JS error on AdminStats module=statsnewsletter"),
]


def known() -> dict:
    lk = {}
    for run, d in tomllib.loads(P.read_text(encoding="utf-8")).items():
        if "_prestashop_" not in run:
            continue
        for s, v in d.items():
            if isinstance(v, dict) and isinstance(v.get("label"), str):
                lk.setdefault(s, v["label"])
    return lk


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # icon-font characters in messages crash a cp1252 console
    dry = "--dry" in sys.argv
    lk, have_all = known(), tomllib.loads(P.read_text(encoding="utf-8"))
    out, n = [], {}
    for r in [Path(a) for a in sys.argv[1:] if a != "--dry"]:
        f = json.loads((r / "findings.json").read_text(encoding="utf-8"))
        f = f if isinstance(f, list) else f.get("findings", f)
        have = have_all.get(r.name, {})
        for x in f:
            s = x["sig"]
            if s in have:
                continue
            lab, note = next(((l, nt) for rx, l, nt in RULES if re.search(rx, s, re.S)), (None, ""))
            if lab is None and s in lk:
                lab, note = lk[s], "same signature labelled in another held-out run"
            if lab is None:
                first = x.get("first") or {}  # Crawljax findings (K7) carry the proxy record instead of a message
                msg = x.get("message") or first.get("msg") or first.get("url", "")
                print(f"UNMATCHED {r.name} | {s[:100]} | {str(msg)[:200]}".replace("\n", " "))
                continue
            n[lab] = n.get(lab, 0) + 1
            out.append(f"[{json.dumps(r.name)}.{json.dumps(s, ensure_ascii=False)}]\nlabel = "
                       f"{json.dumps(lab, ensure_ascii=False)}  # {note} | held-out\nby = \"claude\"\n")
    if not dry and out:
        with P.open("a", encoding="utf-8") as fh:
            fh.write("\n" + "\n".join(out))
        tomllib.loads(P.read_text(encoding="utf-8"))
    print(len(out), "labelled", "(dry)" if dry else "", n)


if __name__ == "__main__":
    main()
