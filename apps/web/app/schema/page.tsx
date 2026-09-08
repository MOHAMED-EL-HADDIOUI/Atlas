"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, PageHead } from "../../components/ui";
import { DataTable } from "../../components/DataTable";

export default function Schema() {
  const [sets, setSets] = useState<any[]>([]);
  const [sel, setSel] = useState("");
  const [cols, setCols] = useState<any[]>([]);
  const [err, setErr] = useState("");
  useEffect(() => {
    (async () => {
      const r = await safe(api.datasets());
      if (r.error) { setErr(r.error); return; }
      const d = r.data?.data || [];
      setSets(d);
      if (d[0]) setSel(d[0].id);
    })();
  }, []);
  useEffect(() => {
    if (!sel) return;
    (async () => {
      const r = await safe(api.schema(sel));
      if (!r.error) setCols(r.data?.columns || r.data?.definition?.columns || []);
    })();
  }, [sel]);
  return (
    <div>
      <PageHead eyebrow="Observe" title="Schema" lede="Inferred types, keys and versions — with drift history instead of silent change." />
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (<>
        <div className="card reveal d1" style={{ marginBottom: 16, display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <label htmlFor="ss" style={{ fontWeight: 600, fontSize: 14 }}>Dataset</label>
          <select id="ss" className="select" style={{ maxWidth: 320 }} value={sel} onChange={e => setSel(e.target.value)}>
            {sets.map((d: any) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </div>
        <Card title={`${cols.length} column(s)`} sub="PK candidates flagged from profiling evidence" delay={2}>
          <DataTable
            columns={[
              { key: "name", label: "Column", mono: true, render: r => <b>{r.name}</b> },
              { key: "type", label: "Type", mono: true },
              { key: "nullable", label: "Nullable", render: r => <Badge tone={r.nullable ? "grey" : "blue"}>{r.nullable ? "yes" : "no"}</Badge> },
              { key: "pk_candidate", label: "Key?", render: r => r.pk_candidate ? <Badge tone="green">PK candidate</Badge> : <span style={{ color: "var(--text-3)" }}>—</span> },
            ]}
            rows={cols} empty="No schema recorded for this dataset yet." />
        </Card>
      </>)}
    </div>
  );
}
