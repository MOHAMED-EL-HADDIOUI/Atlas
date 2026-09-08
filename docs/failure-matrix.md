# Failure matrix (§39): subsystem -> failure -> detection -> retry -> fallback -> data-loss risk -> UX -> recovery
| Subsystem | Failure | Detection | Retry | Fallback | Data-loss risk | User-visible | Recovery |
|---|---|---|---|---|---|---|---|
| Kafka broker down | produce fails | producer error + /ready | 5x backoff, idempotent | DLQ atlas.dlq | none (retained) | pipeline stays RUNNING, lag alert | broker restart, consumer resumes from committed offsets |
| Temporal worker crash | activities timeout | workflow timeout + incident | activity retry x3, workflow retry | manual intervention | none (durable state) | incident OPEN | restart worker, resume from history |
| Flink TM OOM/crash | tasks FAILED | JM failover, RESTARTING | JM restart strategy | bounded rewind via checkpoints | none (exactly-once w/ checkpointing) | run delayed | TM restart, restore latest completed checkpoint |
| Spark executor loss | stage retry | DAGScheduler retry | 4x stage attempts | recompute lineage | none (RDD lineage) | slower run | automatic |
| MinIO pause | S3 503 | write errors | SDK retries | pipeline FAILED + incident | none committed (no partial publish) | incident OPEN | MinIO resume, rerun from last snapshot |
| Postgres restart | conn refused | /ready 503 | pgBouncer-style reconnect | read-only degraded | none (WAL) | 503 on writes | restart, replay WAL |
| Schema breaking change | TYPE_CHANGED | schema diff gate | NO retry (non-retryable) | BLOCK pipeline | none (blocked before write) | BLOCKED + impact report | human approval, migration plan |
| OIDC down | 401s | login failures | none (fail closed) | existing sessions continue to expiry | none | login unavailable | Dex restart; sessions re-auth |
| Trino OOM | query 500 | query error | once, then queue | DuckDB fallback for small previews | none | query error surfaced | coordinator restart |
