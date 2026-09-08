<p align="center"><img src="assets/logo.svg" alt="Atlas logo" width="96" /></p>

# Atlas Architecture

## Planes
```
                  ATLAS
                    |
       +------------+------------+
       |            |            |
    Control       AI Plane    Data Plane
    Go API      Agent Runtime Spark/Flink
    gRPC/REST   Model Gateway Kafka
    Temporal    Tool Layer    Iceberg/S3
    Postgres    Policy Engine Trino
    Metadata    Validation
          +-----+-----+
                |
          Observability (OTel/Prometheus/Grafana) + OpenLineage graph
```

## Pipeline state machine
DRAFT -> DISCOVERING -> PROFILED -> PLANNED -> VALIDATING -> READY -> RUNNING
  -> SUCCEEDED | FAILED -> RETRYING -> RUNNING | PAUSED | CANCELLED | ROLLED_BACK
State is persisted (never inferred from logs alone).

## Separation of concerns (spec ยง80)
OBSERVATION -> REASONING -> PLANNING -> VALIDATION -> EXECUTION -> VERIFICATION.
Never collapse into one LLM call. AI output is a *proposal artifact* (plan JSON),
deterministic validators (SQL AST, schema, policy, dry-run, cost) gate execution.

## Engine selection (ยง82)
small+interactive -> DuckDB/Polars; large batch -> Spark; realtime stateful -> Flink;
SQL federation -> Trino. See services/pipeline/engine_advisor.py.

## Events (Kafka topics)
atlas.source.events, atlas.ingestion.events, atlas.schema.events, atlas.quality.events,
atlas.pipeline.events, atlas.execution.events, atlas.alert.events, atlas.audit.events
Envelope: {event_id, event_type, version, source_id, dataset_id, timestamp, payload, trace_id}.

## Lakehouse
warehouse/{bronze,silver,gold} on Iceberg REST catalog, S3-compatible storage (MinIO dev).
Bronze raw-ish, Silver validated, Gold business-ready. Quarantine: quarantine.<table>.

## Security
OIDC/OAuth2 + JWT, RBAC (ADMIN/DATA_ENGINEER/DATA_ANALYST/VIEWER/OPERATOR),
CredentialReference only in PG (secrets in Vault), TLS, audit logs, tenant scoping
organization -> projects -> {dev,staging,prod}.

---

*Maintained by [Mohamed El Haddioui](https://mohamedelhaddioui.netlify.app/) — [LinkedIn](https://www.linkedin.com/in/mohamed-el-haddioui-ba8ba8170/) ท mohamedelhaddioui99@gmail.com*
