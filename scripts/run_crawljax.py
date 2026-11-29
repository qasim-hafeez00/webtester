"""External baseline K7 (D70): one Crawljax run against a subject app at the B0 budget.

    python scripts/run_crawljax.py --config configs/prestashop.toml --label cjrep --rep 1 [--browsers 4 --minutes 30]

Steps: reset the app (the app must already be up with the run's faults: `webtester app up --faults ...`), write the
run folder runs/<ts>_<app>_crawljax_n<browsers>_<label><rep>/ with Crawljax's config, start the injecting proxy and
the Crawljax container (baselines/crawljax), then summarise into summary.json:
  - states/edges/exit from Crawljax's own summary,
  - exposure: faults whose '[wt-fault] <id> <script> visible' marker the proxy logged,
  - findings: implicit signals only (5xx answers, uncaught page errors, console errors), deduplicated by signature,
    in findings.json, for labelling like every other run (D45),
  - health: the crawl ran to its time cap and the proxy saw traffic.
Client-side faults (BookStack, PrestaShop) are injected by the proxy with the same injected.js the harness uses;
server-side faults (Conduit) come from the app's own FAULTS setting.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from webtester.appctl import AppControl  # noqa: E402
from webtester.config import load_config  # noqa: E402

COMPOSE = ROOT / "baselines" / "crawljax" / "docker-compose.yml"


def _norm(msg: str) -> str:
    msg = re.sub(r"https?://[^\s'\"]+", "<url>", msg)
    return re.sub(r"\d+", "<n>", msg)[:160]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--label", default="cjrep")
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--browsers", type=int, default=4)
    ap.add_argument("--minutes", type=int, default=30)
    a = ap.parse_args()

    cfg = load_config(ROOT / a.config)
    app = cfg.app
    ctl = AppControl(app)
    faults = ctl.running_faults()
    print(f"reset in {ctl.reset():.1f}s; faults: {faults or 'none'}")
    run = ROOT / "runs" / f"{datetime.now():%Y%m%d-%H%M%S}_{app.name}_crawljax_n{a.browsers}_{a.label}{a.rep}"
    run.mkdir(parents=True)

    base = app.base_url.rstrip("/")
    port = int(base.rsplit(":", 1)[1].split("/")[0])
    accounts = []
    for w in range(1, a.browsers + 1):
        acc = app.account(w)
        login = acc.login or app.login
        if login is None:
            continue
        vals = {"email": acc.email, "password": acc.password, "username": acc.username}
        accounts.append({"email": acc.email, "start": acc.start,
                         "login": {"path": login.path, "submit": login.submit,
                                   "fields": {k: v.format(**vals) for k, v in login.fields.items()}}})
    # D70a: one start URL for all browsers; with several role start pages (PrestaShop: back office, shop), a proxy page
    # links them all, so every role's area is reachable as with the harness's per-role start pages
    starts = list(dict.fromkeys(acc["start"] or "/" for acc in accounts)) or ["/"]
    start_url = base + ("/__wt/start" if len(starts) > 1 else starts[0])
    jcfg = {"url": start_url, "base": base, "browsers": a.browsers, "minutes": a.minutes,
            "proxy_host": "proxy", "proxy_port": 8080, "out_dir": "/out/crawljax",
            "chromedriver": "/usr/bin/chromedriver", "wait_event_ms": 500, "wait_reload_ms": 500,
            "accounts": accounts, "avoid_text": list(app.crawler_avoid_text) + list(app.blocked_text)}
    (run / "crawljax_config.json").write_text(json.dumps(jcfg, indent=2), encoding="utf-8")
    inject = (ROOT / app.fault_script) if app.fault_script else None
    env = dict(os.environ, OUT_DIR=str(run), APP_PORT=str(port), START_PAGES=",".join(starts),
               FAULTS=",".join(faults) if inject else "",
               INJECT_DIR=str(inject.parent if inject else run), INJECT_JS=f"/inject/{inject.name}" if inject else "")
    (run / "config.json").write_text(json.dumps({"tool": "crawljax 5.2.3", "app": app.name, "faults": faults,
                                                 "browsers": a.browsers, "minutes": a.minutes, "label": a.label,
                                                 "rep": a.rep, "compose": str(COMPOSE.relative_to(ROOT))}, indent=2),
                                     encoding="utf-8")
    t0 = time.time()
    dc = ["docker", "compose", "-f", str(COMPOSE)]
    # I112: a run killed from outside leaves its proxy up, still writing to the old run folder; compose run would
    # reuse it, so remove any leftover baseline containers first
    subprocess.run(dc + ["down", "--remove-orphans"], env=env, timeout=300)
    rc = subprocess.run(dc + ["run", "--rm", "crawler"], env=env, timeout=(a.minutes + 15) * 60).returncode
    subprocess.run(dc + ["down"], env=env, timeout=300)
    wall = (time.time() - t0) / 60

    cj = {}
    s = run / "crawljax" / "crawljax_summary.json"
    if s.exists():
        cj = json.loads(s.read_text(encoding="utf-8"))
    log = [json.loads(x) for x in (run / "proxy_log.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] \
        if (run / "proxy_log.jsonl").exists() else []
    exposed = sorted({m.split()[1] for m in (r["msg"] for r in log if r["kind"] == "marker")
                      if m.startswith("[wt-fault]") and m.rstrip().endswith("visible")})
    sigs: Counter = Counter()
    first = {}
    for r in log:
        if r["kind"] == "http_5xx":
            path = re.sub(r"\d+", "*", r["url"].split("?")[0].split(str(port), 1)[-1])
            sig = f"http_5xx|{r['method']} {path}|{r['status']}"
        elif r["kind"] in ("page_error", "console_error"):
            sig = f"{r['kind']}|{_norm(r['msg'])}"
        else:
            continue
        sigs[sig] += 1
        first.setdefault(sig, r)
    findings = [{"sig": k, "kind": k.split("|")[0], "occurrences": n, "first": first[k], "status": "unverified"}
                for k, n in sigs.items()]
    (run / "findings.json").write_text(json.dumps(findings, indent=2), encoding="utf-8")
    # Crawljax may end before the cap when it has exhausted the states it finds; that is a valid run (exit recorded)
    inject_errors = sum(r["kind"] == "inject_error" for r in log)
    # D70c: a crawl that stops early with almost no states is broken, not exhausted (BookStack 30 Nov: 1 state in
    # 0.6 min after Crawljax's DOM serializer failed); a small app exhausted early still has its states
    broken = (cj.get("minutes") or 0) < a.minutes / 2 and (cj.get("states") or 0) < 10
    # D70d: with client-side faults on, at least one fault marker (visible or no-change) must arrive; none means the
    # injection was blocked (BookStack's CSP before the nonce fix)
    no_markers = bool(inject and faults) and not any(r["kind"] == "marker" for r in log)
    healthy = rc == 0 and bool(cj) and len(log) > 0 and inject_errors == 0 and not broken and not no_markers
    summary = {"agent": "crawljax", "app": app.name, "label": a.label, "rep": a.rep, "workers": a.browsers,
               "minutes": round(wall, 2), "crawl_minutes": cj.get("minutes"), "states": cj.get("states"),
               "edges": cj.get("edges"), "exit": cj.get("exit"), "faults_enabled": faults,
               "faults_exposed": exposed, "findings": len(findings), "tokens": 0,
               "start_url": start_url, "off_origin_blocked": sum(r["kind"] == "off_origin_blocked" for r in log),
               "health": {"ok": healthy, "returncode": rc, "proxy_events": len(log), "inject_errors": inject_errors,
                          "broken_crawl": broken, "no_markers": no_markers}}
    (run / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("states", "edges", "faults_exposed", "findings", "health")}))
    return 0 if healthy else 1


if __name__ == "__main__":
    sys.exit(main())
