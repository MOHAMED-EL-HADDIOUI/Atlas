// Development fixtures: used ONLY when NEXT_PUBLIC_FIXTURES=1 (explicit opt-in).
// Production always reads the live API via lib/api.ts.
export const fixtures = {
  health: { status: "ok", service: "atlas-api" },
  datasets: { data: [
    { id: "ds-orders", name: "orders", schema_version: 2 },
    { id: "ds-customers", name: "customers", schema_version: 1 },
    { id: "ds-events", name: "events", schema_version: 3 },
  ]},
  quality: (score = 0.94) => ({ data: [{ score, details: { completeness: 0.99, validity: 0.93 }, created_at: new Date().toISOString() }] }),
  pipelines: { data: [
    { id: "pipe-orders", name: "orders_pipeline", version: 4 },
    { id: "pipe-revenue", name: "revenue_daily", version: 2 },
  ]},
  runs: { data: [
    { id: "run-a1", pipeline_id: "pipe-orders", state: "SUCCEEDED", run_uid: "run_a1" },
    { id: "run-a2", pipeline_id: "pipe-orders", state: "RUNNING", run_uid: "run_a2" },
    { id: "run-b1", pipeline_id: "pipe-revenue", state: "FAILED", run_uid: "run_b1" },
  ]},
  lineage: { edges: [
    { src: "pg.src_orders", dst: "bronze.orders", kind: "PRODUCES" },
    { src: "bronze.orders", dst: "silver.orders", kind: "TRANSFORMS" },
    { src: "silver.orders", dst: "gold.revenue_daily", kind: "DERIVES_FROM" },
  ]},
  incidents: { data: [
    { id: "inc-1", status: "OPEN", root_cause: "TYPE_CHANGED customer_id INT→STRING", created_at: new Date().toISOString() },
  ]},
};
