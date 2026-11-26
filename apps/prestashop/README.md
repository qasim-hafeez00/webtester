# PrestaShop: held-out subject app (WebTestPilot benchmark), D51, D52

```
python -m webtester --config configs/prestashop.toml app up --faults all    # first start: image build + install, ~5 min
python -m webtester --config configs/prestashop.toml app reset              # about 7 s
```
URL: http://127.0.0.1:4400 (shop), http://127.0.0.1:4400/webtestpilot/index.php (back office).
Accounts: `sellerNN@prestashop.test` (back office, SuperAdmin), `buyerNN@prestashop.test` (shop customer), NN = 01..16,
password `Worker-pw-2026`; the benchmark's `admin@admin.com` / `admin12345` and `auto.customer@example.com` / `mypassword`.

## Provenance

| Part | Source | Version | Changed? |
|---|---|---|---|
| App | `prestashop/prestashop:8.2.8-apache` (digest pinned in `environment/app.Dockerfile`) | 8.2.8 | no |
| DB | `mysql:5.7` | 5.7 | flags only (E3) |
| `environment/*` | [code-philia/WebTestPilot-benchmark](https://github.com/code-philia/WebTestPilot-benchmark) `prestashop/environment/` | commit `b3055bf7` | **no** (byte-identical, `VENDORED.sha256`) |
| `docker-compose.yml`, `agentic/*` | written by us (D52) | | |

License: the WebTestPilot repository is CC BY 4.0 (Teoh et al., FSE 2026, doi 10.1145/3797115); the benchmark
sub-repository has no license file of its own (I21).

## Adaptations (D52)

| # | Change | Why |
|---|---|---|
| E1 | `PS_DOMAIN=127.0.0.1:4400`, port 4400 | the shop redirects every request to its domain; theirs is the in-network `webapp` |
| E2 | no per-task `browser` container | our harness drives its own browsers; one long-lived stack per run, not one stack per bug |
| E3 | MySQL `--innodb-file-per-table=0 --innodb-flush-log-at-trx-commit=2 --innodb-doublewrite=0` | snapshot restore (276 tables) 16 s -> about 7 s on Docker Desktop; queries and data unchanged |
| E4 | `seed-loader` runs `agentic/setup.sh`: their seed and customer, then 16 sellers and 16 buyers, then a snapshot | parallel workers need their own accounts; reset restores the snapshot (`agentic/reset.sh`) |

The benchmark's faults (`prestashop/bugs/`) were **not read** when this setup was written (I50). They are read, built
into `faults/injected.js` and judged for reachability only after the v5.0.1 lock (D51 section 6).
