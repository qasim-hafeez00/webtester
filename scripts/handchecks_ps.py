"""Scripted reproduction of the held-out hand checks HC1-HC8 (docs/heldout_handchecks.md) on the CLEAN PrestaShop
(`webtester --config configs/prestashop.toml app up --faults none`, then `app reset`). D51 s7: a new bug counts only
after the author confirms it; this script gathers the evidence (screenshots, page text, attributes, console errors)
into logs/experiments/handchecks/<timestamp>/ and a report.md for the author to read and confirm or reject.
Steps follow the recorded trails of the findings. Outside origins are blocked as in the harness, except in HC4's
second variant, which allows them to tell a sandbox effect from an app bug.

    python scripts/handchecks_ps.py [--only HC1,HC5] [--headed]
"""
from __future__ import annotations

import json
import re
import sys
import traceback
from datetime import datetime
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:4400"
SELLER = ("seller02@prestashop.test", "Worker-pw-2026")
BUYER = ("buyer01@prestashop.test", "Worker-pw-2026")
OUT = ROOT / "logs/experiments/handchecks" / datetime.now().strftime("%Y%m%d-%H%M%S")


def same_origin_only(route):
    url = route.request.url
    if url.startswith(BASE) or url.startswith("data:") or url.startswith("blob:"):
        route.continue_()
    else:
        route.abort("blockedbyclient")


def seller_login(page: Page) -> None:
    page.goto(f"{BASE}/webtestpilot/index.php?controller=AdminLogin")
    page.locator("#email").fill(SELLER[0])
    page.locator("#passwd").fill(SELLER[1])
    page.locator("#submit_login, button[name=submitLogin]").first.click()
    page.wait_for_load_state("networkidle")


def buyer_login(page: Page) -> None:
    page.goto(f"{BASE}/login")
    page.locator("form#login-form input[name=email], input[name=email]").first.fill(BUYER[0])
    page.locator("form#login-form input[name=password], input[name=password]").first.fill(BUYER[1])
    page.locator("form#login-form button[type=submit], #submit-login").first.click()
    page.wait_for_load_state("networkidle")


def bo(page: Page, controller: str, extra: str = "") -> None:
    """Open a back-office controller with a valid token: take the link from the current page's menu if present,
    else open it without a token and follow PrestaShop's 'invalid token' continue link."""
    link = page.locator(f'a[href*="controller={controller}&"], a[href*="controller={controller}"]').first
    href = link.get_attribute("href") if link.count() else None
    if href:
        url = href if href.startswith("http") else f"{BASE}/webtestpilot/{href.lstrip('/')}"
        page.goto(url + extra)
    else:
        page.goto(f"{BASE}/webtestpilot/index.php?controller={controller}{extra}")
        cont = page.locator("a", has_text=re.compile("continue|proceed|Click here", re.I)).first
        if cont.count():
            cont.click()
    page.wait_for_load_state("networkidle")


def text_around(page: Page, word: str, width: int = 80) -> list[str]:
    body = page.locator("body").inner_text()
    return [body[max(0, m.start() - width): m.end() + width].replace("\n", " ")
            for m in re.finditer(re.escape(word), body)][:5]


# ------------------------------------------------------------------------------------------------- the checks
def hc1(page, ev):
    seller_login(page)
    bo(page, "AdminCarriers")
    page.get_by_role("link", name=re.compile("Add new carrier", re.I)).first.click()
    page.wait_for_load_state("networkidle")
    ev["url"] = page.url
    ev["undefined_in_text"] = text_around(page, "undefined")
    ev["verdict_hint"] = "reproduced" if ev["undefined_in_text"] else "not reproduced"


def hc2(page, ev):
    seller_login(page)
    bo(page, "AdminCarriers")
    page.get_by_role("link", name=re.compile("Add new carrier", re.I)).first.click()
    page.wait_for_load_state("networkidle")
    results = {}
    for label, value in (("empty", ""), ("spaces", "   ")):
        page.reload()
        page.wait_for_load_state("networkidle")
        page.locator("input[name=name]").first.fill(value)
        page.locator("input[name^=delay]").first.fill("1-2 days")
        page.get_by_role("link", name=re.compile("^Next$", re.I)).first.click()
        page.wait_for_timeout(2500)
        errors = page.locator(".alert-danger, .has-error, .error").all_inner_texts()
        step2 = page.locator("#step-2, .step2, [id*=step_2]").first
        results[label] = {"errors": [e.strip()[:200] for e in errors if e.strip()],
                          "advanced": bool(step2.count() and step2.is_visible())}
        page.screenshot(path=str(OUT / f"HC2_{label}.png"), full_page=True)
    ev["results"] = results
    ev["verdict_hint"] = ("reproduced" if results["empty"]["errors"] and not results["spaces"]["errors"]
                          else "not reproduced")


def hc3(page, ev):
    seller_login(page)
    q = page.locator("#bo_query, input[name=bo_query]").first
    q.fill("%")
    q.press("Enter")
    page.wait_for_load_state("networkidle")
    ev["url"] = page.url
    body = page.locator("body").inner_text()
    ev["summary"] = re.findall(r"\d+\s+results?[^\n]{0,80}", body)[:5]
    ev["percent_in_results"] = len(re.findall("%", body))
    ev["verdict_hint"] = "read the screenshot: do the listed results contain '%'?"


def hc4(page, ev, allow_outside: bool):
    seller_login(page)
    bo(page, "AdminDashboard")
    page.wait_for_timeout(40000)
    spinners = page.locator(".loading, .spinner, [class*=loading]:visible, .fa-spin:visible")
    ev["visible_loading_indicators_after_40s"] = spinners.count()
    ev["outside_origins"] = "allowed" if allow_outside else "blocked (as the harness)"


def hc5(page, ev):
    buyer_login(page)
    out = {}
    for order in ("country_then_state", "state_then_country"):
        page.goto(f"{BASE}/address")
        page.wait_for_load_state("networkidle")
        page.locator("input[name=alias]").fill(f"HC5 {order}")
        page.locator("input[name=address1]").fill("123 Main St")
        page.locator("input[name=city]").fill("New York")
        page.locator("input[name=postcode]").fill("10001")
        # the default country (United Kingdom) has no states: the State list appears once United States is chosen
        page.locator("select[name=id_country]").select_option(label="United States")
        page.wait_for_selector("select[name=id_state]", timeout=10000)
        page.wait_for_timeout(1500)
        page.locator("select[name=id_state]").select_option(label="New York")
        if order == "state_then_country":  # the worker's order: Country chosen (again) after the State
            page.locator("select[name=id_country]").select_option(label="United States")
            page.wait_for_timeout(3000)
        state_before_save = page.locator("select[name=id_state] option:checked").inner_text()
        page.locator("form button[type=submit]").last.click()
        page.wait_for_load_state("networkidle")
        errs = [e.strip()[:200] for e in page.locator(".alert-danger, .help-block li, .form-control-comment.error")
                .all_inner_texts() if e.strip()]
        page.screenshot(path=str(OUT / f"HC5_{order}.png"), full_page=True)
        out[order] = {"state_shown_before_save": state_before_save.strip(), "after_save_url": page.url,
                      "errors": errs, "saved": "/addresses" in page.url}
    ev["results"] = out
    ok = out["country_then_state"]["saved"]
    ev["verdict_hint"] = ("not a bug: saves when Country is chosen first; the State reset follows the Country change"
                          if ok and not out["state_then_country"]["saved"] else "read the results")


def hc6(page, ev):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)[:300]))
    page.on("console", lambda m: errors.append("console: " + m.text[:300]) if m.type == "error" else None)
    seller_login(page)
    errors.clear()
    bo(page, "AdminStats", "&module=statsnewsletter")
    page.wait_for_timeout(5000)
    ev["url"] = page.url
    ev["errors"] = errors
    ev["verdict_hint"] = "reproduced" if any("reading 'data'" in e for e in errors) else "not reproduced"


def hc7(page, ev):
    page.goto(f"{BASE}/women/2-9-brown-bear-printed-sweater.html")
    page.wait_for_load_state("networkidle")
    page.get_by_role("tab", name=re.compile("Product Details", re.I)).first.click()
    page.wait_for_timeout(1500)
    tabs = []
    for t in page.get_by_role("tab").all():
        ctl = t.get_attribute("aria-controls") or (t.get_attribute("href") or "").lstrip("#")
        panel = page.locator(f"#{ctl}") if ctl else None
        tabs.append({"tab": t.inner_text().strip()[:40], "aria-selected": t.get_attribute("aria-selected"),
                     "class": t.get_attribute("class"), "panel": ctl,
                     "panel_visible": bool(panel and panel.count() and panel.first.is_visible())})
    ev["tabs"] = tabs
    bad = [t for t in tabs if t["aria-selected"] == "true" and not t["panel_visible"]]
    ev["verdict_hint"] = f"reproduced ({bad[0]['tab']} selected, panel hidden)" if bad else "not reproduced"


def hc8(page, ev):
    seller_login(page)
    bo(page, "AdminAttributesGroups")
    out = {}
    for label, value in (("empty", ""), ("spaces", "   ")):
        bo(page, "AdminAttributesGroups", "&addattribute_group")
        page.locator("input[name=name_1]").fill(value)
        page.locator("input[name=public_name_1]").fill(f"HC8 {label}")
        page.locator("button[name=submitAddattribute_group]").click()
        page.wait_for_load_state("networkidle")
        errs = [e.strip()[:200] for e in page.locator(".alert-danger").all_inner_texts() if e.strip()]
        ok = [e.strip()[:200] for e in page.locator(".alert-success").all_inner_texts() if e.strip()]
        page.screenshot(path=str(OUT / f"HC8_{label}.png"), full_page=True)
        out[label] = {"errors": errs, "success": ok, "url": page.url}
    ev["results"] = out
    ev["verdict_hint"] = ("reproduced" if out["empty"]["errors"] and out["spaces"]["success"] else "not reproduced")


def hc9(page, ev):
    bad = []
    page.on("console", lambda m: bad.append(m.text[:200]) if m.type == "error" else None)
    page.on("response", lambda r: ev.setdefault("html_answers_to_xhr", []).append(r.url[:200])
            if r.request.resource_type in ("xhr", "fetch") and "text/html" in (r.headers.get("content-type") or "")
            else None)
    page.goto(f"{BASE}/")
    page.wait_for_timeout(5000)
    ev["guest_console_errors"] = list(bad)
    bad.clear()
    buyer_login(page)
    page.goto(f"{BASE}/")
    page.wait_for_timeout(5000)
    ev["buyer_console_errors"] = list(bad)
    ev["verdict_hint"] = "reproduced" if any("not valid JSON" in e for e in ev["guest_console_errors"]
                                             + ev["buyer_console_errors"]) else "not reproduced"


def hc10(page, ev):
    from urllib.parse import quote
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)[:300]))
    u = f"{BASE}/password-recovery"
    for _ in range(3):
        u = f"{BASE}/login?back=" + quote(u, safe="")
        page.goto(u)
        page.wait_for_timeout(2000)
    ev["errors"] = errors
    ev["verdict_hint"] = "reproduced" if any("reading 'label'" in e for e in errors) else "not reproduced"


CHECKS = {"HC1": hc1, "HC2": hc2, "HC3": hc3, "HC4a": lambda p, e: hc4(p, e, False),
          "HC4b": lambda p, e: hc4(p, e, True), "HC5": hc5, "HC6": hc6, "HC7": hc7, "HC8": hc8, "HC9": hc9, "HC10": hc10}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else list(CHECKS)
    OUT.mkdir(parents=True, exist_ok=True)
    report = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless="--headed" not in sys.argv)
        for name in only:
            ctx = browser.new_context(viewport={"width": 1366, "height": 900})
            if name != "HC4b":
                ctx.route("**/*", same_origin_only)
            page = ctx.new_page()
            ev: dict = {}
            try:
                CHECKS[name](page, ev)
            except Exception as e:  # one failed check must not stop the others
                ev["error"] = f"{type(e).__name__}: {e}"[:500]
                ev["traceback"] = traceback.format_exc()[-1500:]
            try:
                page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
            except Exception:
                pass
            report[name] = ev
            print(name, ev.get("verdict_hint") or ev.get("error"))
            ctx.close()
        browser.close()
    (OUT / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md = ["# Hand checks HC1-HC8, scripted evidence", "", f"Clean shop, {datetime.now():%d %b %Y %H:%M}. "
          "Screenshots beside this file. The author confirms or rejects each.", ""]
    for k, v in report.items():
        md += [f"## {k}", "", "```json", json.dumps({x: y for x, y in v.items() if x != "traceback"}, indent=1,
                                                       ensure_ascii=False), "```", ""]
    (OUT / "report.md").write_text("\n".join(md), encoding="utf-8")
    print("wrote", OUT / "report.md")


if __name__ == "__main__":
    main()
