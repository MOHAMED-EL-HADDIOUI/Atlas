<p align="center">
  <img src="assets/logo.svg" alt="Atlas logo" width="120" />
</p>

<h1 align="center">Atlas</h1>

<p align="center"><b>Data, understood before transformed.</b></p>

<p align="center">
  <a href="LIVE_VERIFICATION.md"><img alt="live verified" src="https://img.shields.io/badge/live-verified-30d158?style=flat-square" /></a>
  <img alt="tests" src="https://img.shields.io/badge/tests-30_passed-0071e3?style=flat-square" />
  <img alt="e2e" src="https://img.shields.io/badge/e2e-13/13-0071e3?style=flat-square" />
  <img alt="license" src="https://img.shields.io/badge/license-MIT-a1a1a6?style=flat-square" />
</p>

<p align="center">
  Autonomous data engineering: profile every source, detect quality problems,
  generate the pipeline, validate it, execute it — and show its work.<br />
  <b>AI may propose. Deterministic systems decide.</b>
</p>

<p align="center">
  <a href="#start-in-5-minutes"><b>Quickstart</b></a> ·
  <a href="ARCHITECTURE.md">Architecture</a> ·
  <a href="docs/">Docs</a> ·
  <a href="LIVE_VERIFICATION.md">Live proof</a> ·
  <a href="http://localhost:3000">UI</a>
</p>

---

## Why Atlas

| Instead of… | Atlas… |
|---|---|
| Moving bytes blindly | Profiles, infers schema and scores quality **before** transforming |
| Black-box AI pipelines | Proposes typed artifacts, then validates with SQL / schema / policy / cost gates |
| Silent data loss | Quarantines bad rows with reasons, reconciles every run |
| Mystery failures | Lineage with provenance, evidence-first incidents, guided recovery |

## The flow

```
Source → Discover → Profile → Quality → Plan → Validate → Execute → Verify → Publish
```

## Start in 5 minutes

```bash
git clone https://github.com/MOHAMED-EL-HADDIOUI/Atlas.git && cd Atlas
pip install -r requirements.txt
python scripts/generate_data.py --out demo_data
python cli/atlas.py profile --source demo_data/orders.csv
python cli/atlas.py pipeline dry-run --spec examples/orders_pipeline.yaml
```

## Go distributed

```bash
docker compose -f docker-compose.prod.yml up -d   # PG · Kafka · MinIO · Temporal · Iceberg · Trino · Flink · Spark …
python scripts/ensure_topics.py
make e2e    # 13/13 live checks, non-zero on failure
make demo   # 15-step automated demo
```

Then open **http://localhost:3000** — dashboard, quality rings, lineage graph, AI copilot with evidence.

## Under the hood

- **Control plane** — Go gateway: JWT/OIDC, RBAC, idempotent runs, Kafka events, Prometheus metrics
- **Data plane** — Spark (batch) · Flink (streaming, checkpointed) · DuckDB/Polars (interactive) · Trino (federation)
- **Lakehouse** — Iceberg on MinIO/S3: bronze / silver / gold + quarantine, snapshots, time travel
- **Orchestration** — Temporal durable workflows with retry budgets and incident escalation
- **AI plane** — 8 specialist agents behind a policy gate; every answer carries evidence
- **Trust** — OpenLineage lineage, data contracts, Vault-only secrets, multi-tenant isolation

Details: [ARCHITECTURE.md](ARCHITECTURE.md) · [docs/](docs/) · [ADRs](docs/adr/)

## Verified, not claimed

Every integration in [`LIVE_VERIFICATION.md`](LIVE_VERIFICATION.md) links to observed runtime
evidence — real brokers, real tables, real snapshots. No mocks on the golden path.

## Project layout

```
apps/          api (Go) · worker · ai · web (Next.js)
services/      discovery · profiler · quality · schema · pipeline · execution · lineage · anomaly · optimizer
engines/       spark · flink · polars · duckdb
connectors/    postgres · mysql · sqlite · clickhouse · kafka · rest · graphql · s3 · files
packages/      proto · schemas · sdk · auth · observability · common
infrastructure/ docker · kubernetes · helm · terraform · dex · trino · flink
tests/         unit · integration · distributed · e2e · contract · security · chaos · performance
```

## Author

**Mohamed El Haddioui** — Data Engineering · Distributed Systems · AI

- LinkedIn: https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/
- Email: mohamedelhaddioui99@gmail.com
- Portfolio: https://mohamedelhaddioui.netlify.app/

## License

MIT — see [LICENSE](LICENSE).
