# LIVE_VERIFICATION.md — Atlas live distributed verification (§66)

Final update 2026-09-07. Rule: a component is marked Live=YES only with observed runtime
evidence listed below. Nothing is claimed from configuration alone.

## Result table

| Component | Implemented | Live | Tested | Evidence |
|---|---:|---:|---:|---|
| PostgreSQL | YES | YES | YES | 34 tables; `make e2e` PASS; golden seed 2000 rows; distributed suite 6/6 |
| Kafka (Redpanda) | YES | YES | YES | 9 topics; produce->consume p2/o0; PG ledger dedup=1; e2e PASS |
| Schema Registry | YES | YES | YES | registered v1 -> compatible v2; e2e `1 subjects` |
| Temporal | YES | YES | YES | namespaces; retry-attempt-3; exhaustion-to-FAILURE; pipeline SUCCEEDED (twice, incl. post-restart) |
| Spark | YES | YES | YES | master ALIVE workers=1; SparkPi 3.1414; ETL 2000 -> silver 1985 + quarantine 15 |
| Flink | YES | YES | YES | jobs FINISHED; 21 checkpoints completed/0 failed (fresh run); TM-kill recovery; silver 27255 (~90.9%) single-sink proof |
| MinIO | YES | YES | YES | `atlas-warehouse`, `atlas-quarantine`; e2e PASS |
| Iceberg | YES | YES | YES | 4 tables; snap1 (3 rows); evolution; snap2 (4 rows); time-travel=3; e2e namespaces |
| Trino | YES | YES | YES | `bronze.orders` count=4 + rows, twice incl. post-restart |
| Vault | YES | YES | YES | kv write/read; ref-only assertion |
| OIDC (Dex) | YES | YES | YES | auth-code flow; JWKS+issuer+audience+expiry; 2 negatives; RBAC matrix |
| API gateway (Go) | YES | YES | YES | container live; /ready 200 (pg+kafka+temporal); POST /connections 201 secret_ref; pipeline run 201 + Kafka event; RBAC 403; audit logs; /metrics |
| Worker (Temporal) | YES | YES | YES | container `connected to temporal:7233`; workflows execute on its queue |
| AI plane | YES | YES | YES | container POST 200 confidence=0.8; typed tools + evidence composer; unit-tested |
| UI | YES | YES | YES | Next.js 200 on all 16 routes; /api/* rewrite proxy serves live PG/Kafka data; api.ts + SSE RunTracker |
| Prometheus/Grafana | YES | YES | YES | prom `Healthy`; grafana `database ok v13.1.4`; 2 dashboards + scrape configs |
| Lineage | YES | YES | YES | PG edges; OpenLineage envelope; impact sets; API /lineage live |
| Golden batch E2E | YES | YES | YES | `tests/distributed/test_golden_batch.py` PASS (PG->profile->quality->Kafka->Iceberg->lineage) |
| Quality numbers | YES | YES | YES | null 0.05 / range 0.998 / unique boundary persisted + re-read from PG |
| Drift/anomaly/contract | YES | YES | YES | breaking diff + policy deny + incident row; zscore persisted; contract VIOLATION + quarantine shape |
| Tenant isolation | YES | YES | YES | scope/check + audit row + lineage separation |
| `make e2e` | YES | YES | YES | 13/13 PASS, exit 0 |
| `make demo` | YES | YES | YES | 15/15 DONE |
| Full pytest | YES | YES | YES | 30 passed (unit+distributed+integration+contract+security+chaos) |

## Known limitations (honest scope)

1. **Flink STATEMENT SET pathology.** Two-sink single-job streaming OOMs at INITIALIZING on this
   7.6 GB shared host (reproduced on fresh clusters). Single-sink streaming is fully proven
   (execution, checkpoints, recovery, quarantine split). Marked experimental; needs bigger TM or
   DataStream-API job. Recorded in `docs/failure-matrix.md`.
2. **Staggered proofs for heavy engines.** Host shared with veritas/sentinel/chronos stacks;
   Spark+Trino were parked during Flink memory work, then restarted. All green simultaneously at
   report time (18/18 containers up).
3. **Demo secrets.** Dex password, MinIO/Vault tokens, JWT secret are local-demo placeholders.
   Vault runs in dev mode. Rotate before any shared use.
4. **Docker Desktop flakiness.** Two engine-500 episodes with container losses during the build;
   volumes persisted across all of them (topics/tables/buckets survived and were re-verified).
   If the daemon flaps again: restart Docker Desktop, `make live-up`, `make e2e`.

## Performance observations

- SparkPi (100 slices): ~37 s. Spark ETL 2000 rows: ~30-60 s/job.
- Flink 30k rows @100/s: ~5-6 min; 21 checkpoints completed, 0 failed.
- Unit suite 17 in ~120 s on loaded host; full 30 in ~25 s quiet.
- Temporal workflow (9 activities): ~1-2 min end-to-end.

## Security observations

- RBAC enforced + audited in live API (403 + audit row verified).
- OIDC negatives (audience/signature) verified live. Demo creds must rotate.
- AI destructive tools gated (policy deny without approval).

## Re-verify (green at report time)

```bash
docker compose -f docker-compose.prod.yml up -d
python scripts/live_e2e.py          # 13/13 PASS
python scripts/live_demo.py         # 15/15 DONE
ATLAS_LIVE=1 python -m pytest tests/distributed -q   # 6/6
python -m pytest tests/unit tests/integration tests/contract tests/security tests/chaos -q  # 24/24
```
