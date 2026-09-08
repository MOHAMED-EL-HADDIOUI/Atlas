"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Empty, PageHead } from "../../components/ui";
import { DataTable } from "../../components/DataTable";
import { I } from "../../components/icons";

export default function Datasets() {
  const [rows, setRows] = useState<any[]>([]);
  const [q, setQ] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => {
    (async () => {
      const r = await safe(api.datasets());
      if (r.error) { setErr(r.error); return; }
      setRows(r.data?.data || r.data?.datasets || []);
    })();
  }, []);
  const list = rows.filter(r => (r.name || "").toLowerCase().includes(q.toLowerCase()));
  return (
    <div>
      <PageHead eyebrow="Observe" title="Datasets" lede="Every dataset Atlas has discovered, with its schema version and health."
        actions={<Link href="/sources" className="btn btn-primary" style={{ textDecoration: "none" }}>Connect source</Link>} />
      <div className="card reveal d1" style={{ marginBottom: 16 }}>
        <div className="search"><I.search size={16} /><input className="input" placeholder="Search datasets…" value={q} onChange={e => setQ(e.target.value)} aria-label="Search datasets" /></div>
      </div>
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (
        <div className="reveal d2">
          <DataTable
            columns={[
              { key: "name", label: "Dataset", render: r => <Link href={`/datasets/${r.id}`}>{r.name}</Link> },
              { key: "schema_version", label: "Schema", render: r => <span className="mono">v{r.schema_version ?? 1}</span>, num: true },
              { key: "id", label: "ID", render: r => <span className="mono" style={{ color: "var(--text-3)" }}>{String(r.id).slice(0, 12)}</span> },
              { key: "health", label: "Health", render: () => <Badge tone="green">Monitored</Badge> },
            ]}
            rows={list} empty="No datasets match." />
        </div>
      )}
    </div>
  );
}
