"""mitmproxy addon for the external baseline (D70): makes our client-side faults and our measurement tool-independent.

- Requests to 127.0.0.1:<APP_PORT> or localhost:<APP_PORT> go to <UPSTREAM_HOST>:<APP_PORT> (the app on the Docker
  host); the Host header is kept, so the app sees the address it was configured with.
- Every HTML page gets, as the first children of <head>: the enabled fault ids (window.__WT_FAULTS__), a prelude that
  forwards '[wt-fault]' markers, console errors, uncaught errors and rejected promises to /__wt/log by sendBeacon,
  and <script src="/__wt/injected.js"> (the same injected.js our harness adds as a Playwright init script).
- /__wt/injected.js is served from INJECT_JS; /__wt/log is logged and answered 204 (never reaches the app).
- Every 5xx answer from the app is logged.
Log: one JSON object per line in LOG_PATH.

Difference from our harness (reported): an inline <head> script runs slightly later than a Playwright init script
(after the parser reaches <head>, not before any document script); all faults' triggers wait for page content, so
the order is the same in practice.

Env: APP_PORT, UPSTREAM_HOST (default host.docker.internal), FAULTS (comma list), INJECT_JS, LOG_PATH.
"""
import json
import os
import re
import time

from mitmproxy import http

APP_PORT = int(os.environ.get("APP_PORT", "4400"))
UPSTREAM = os.environ.get("UPSTREAM_HOST", "host.docker.internal")
FAULTS = [f for f in os.environ.get("FAULTS", "").split(",") if f]
INJECT_JS = os.environ.get("INJECT_JS", "")
LOG_PATH = os.environ.get("LOG_PATH", "/out/proxy_log.jsonl")

PRELUDE = (
    "<script>(function(){window.__WT_FAULTS__=" + json.dumps(FAULTS) + ";"
    "var s=function(k,m){try{navigator.sendBeacon('/__wt/log',JSON.stringify({k:k,m:String(m).slice(0,2000),u:location.href}))}catch(e){}};"
    "var d=console.debug,er=console.error;"
    "console.debug=function(){var m=[].join.call(arguments,' ');if(m.indexOf('[wt-fault')===0)s('marker',m);return d.apply(console,arguments)};"
    "console.error=function(){s('console_error',[].join.call(arguments,' '));return er.apply(console,arguments)};"
    "window.addEventListener('error',function(e){s('page_error',e.message)});"
    "window.addEventListener('unhandledrejection',function(e){var r=e.reason;s('page_error','unhandled rejection: '+(r&&r.message||r))});"
    "})();</script>"
)
TAG = '<script src="/__wt/injected.js"></script>' if INJECT_JS and FAULTS else ""
_HEAD = re.compile(r"<head(\s[^>]*)?>", re.I)


def _log(rec: dict) -> None:
    rec["t"] = round(time.time(), 3)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


class Inject:
    def request(self, flow: http.HTTPFlow) -> None:
        r = flow.request
        if r.host in ("127.0.0.1", "localhost") and r.port == APP_PORT:
            host_header = f"{r.host}:{r.port}"
            r.host = UPSTREAM
            r.headers["Host"] = host_header
        if r.path.startswith("/__wt/log"):
            try:
                rec = json.loads(r.get_text() or "{}")
            except ValueError:
                rec = {"k": "beacon", "m": (r.get_text() or "")[:2000]}
            _log({"kind": rec.get("k", "beacon"), "msg": rec.get("m", ""), "url": rec.get("u", "")})
            flow.response = http.Response.make(204)
        elif r.path.startswith("/__wt/injected.js"):
            body = open(INJECT_JS, "rb").read() if INJECT_JS else b""
            flow.response = http.Response.make(200, body, {"Content-Type": "application/javascript",
                                                            "Cache-Control": "max-age=3600"})

    def response(self, flow: http.HTTPFlow) -> None:
        resp = flow.response
        if resp is None or flow.request.path.startswith("/__wt/"):
            return
        if resp.status_code >= 500:
            _log({"kind": "http_5xx", "method": flow.request.method, "url": flow.request.pretty_url,
                  "status": resp.status_code})
        if "text/html" in resp.headers.get("content-type", "") and resp.status_code < 400:
            text = resp.get_text(strict=False)
            if text and _HEAD.search(text):
                resp.set_text(_HEAD.sub(lambda m: m.group(0) + PRELUDE + TAG, text, count=1))


addons = [Inject()]
