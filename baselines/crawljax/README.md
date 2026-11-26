# External baseline K7: Crawljax 5.2.3 (D70)

A specification-free crawler from the literature (Mesbah et al.; the reference tool of AutoE2E's comparison), run
against our subject apps at the B0 budget: 4 headless Chrome browsers, 30 minutes, the same accounts (roles
alternate), the same reset, the same faults.

```
python -m webtester --config configs/prestashop.toml app up --faults all
python scripts/run_crawljax.py --config configs/prestashop.toml --label cjrep --rep 1
```

| Part | What | Changed? |
|---|---|---|
| Crawljax | `com.crawljax:crawljax-core:5.2.3` (Maven Central), default strategy: click default elements, random form input, unlimited depth and states, time cap | no |
| `src/main/java/wt/CrawljaxBaseline.java` | our wrapper: browser provider (headless Chrome through the proxy incl. loopback, image's chromedriver), login per browser slot, logout and run-breaking controls not clicked, summary plugin | written by us |
| `proxy/inject.py` | mitmproxy addon: maps 127.0.0.1:<port> to the Docker host, injects the fault list + beacon prelude + our `injected.js` into every HTML page, logs 5xx and beacons | written by us |
| `Dockerfile` | Maven build + `selenium/standalone-chrome` run image (pin the digest for counted runs and record it in D70) | written by us |

**Oracle.** Crawljax has no functional oracle. Its findings are implicit signals (5xx, uncaught page errors, console
errors) seen by the proxy; client-side injected faults can only be exposed (marker), not detected. That is the point of
the comparison (K7: B4 vs an external spec-free baseline at equal budget), reported with its exposure and states.

**Status (27 Nov 2026):** written, not yet built or run: the held-out runs use the laptop until they end, and B0 is
time-bound, so no build load is added while they run.
