# 004 Temporal orchestration

Durable 9-stage workflow, per-activity retry/timeout/heartbeat. Rejected Airflow (batch-DAG bias) and ad-hoc queues (no durability). Verified: retry-then-succeed + exhaustion-to-incident.