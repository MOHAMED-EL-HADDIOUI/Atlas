# Diagrams (mermaid)
```mermaid
flowchart LR
  PG[(Postgres)] --> K[Kafka] --> F[Flink] --> B[Lakehouse Bronze]
  B --> S[Spark Silver] --> G[Gold] --> T[Trino] --> UI[Dashboards]
  API[Go API] --> TMP[Temporal] --> W[Worker]
  AI[AI Agents] -.propose.-> API
```
```mermaid
stateDiagram-v2
  [*] --> DRAFT --> DISCOVERING --> PROFILED --> PLANNED --> VALIDATING --> READY --> RUNNING --> SUCCEEDED
  RUNNING --> FAILED --> RETRYING --> RUNNING
  FAILED --> ROLLED_BACK
```
