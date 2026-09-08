"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, PageHead } from "../../components/ui";
import { DataTable } from "../../components/DataTable";

export default function Sources() {
  const [rows, setRows] = useState<any[]>([]);
  const [err, setErr] = useState("");
  useEffect(() => {
    (async () => {
      const r = await safe(api.datasets());
      if (r.error) { setErr(r.error); return; }
      setRows(r.data?.data || []);
    })();
  }, []);
  const kinds = ["PostgreSQL", "CSV / Parquet", "REST API", "Kafka", "S3"];
  return (
    <div>
      <PageHead eyebrow="Build" title="Sources" lede="Connect once. Atlas discovers datasets, infers schema and recommends an ingestion strategy — with reasons." />
      <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", marginBottom: 16 }}>
        {kinds.map((k, i) => (
          <div key={k} className={`card hover reveal d${i + 1}`} style={{ textAlign: "center", padding: "18px 12px" }}>
            <b style={{ fontSize: 14 }}>{k}</b>
            <p className="card-sub" style={{ marginTop: 4 }}>Supported</p>
          </div>
        ))}
      </div>
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (
        <Card title="Discovered datasets" sub="From all connected sources" delay={2}>
          <DataTable
            columns={[
              { key: "name", label: "Dataset", render: r => <b>{r.name}</b> },
              { key: "schema_version", label: "Schema", render: r => <span className="mono">v{r.schema_version ?? 1}</span> },
              { key: "ok", label: "State", render: () => <Badge tone="green">Discovered</Badge> },
            ]}
            rows={rows} empty="Connect a source to discover datasets." />
        </Card>
      )}
    </div>
  );
}
