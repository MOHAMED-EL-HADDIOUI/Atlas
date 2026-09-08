"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, PageHead, stateTone } from "../../components/ui";
import { DataTable } from "../../components/DataTable";

export default function Pipelines() {
  const [rows, setRows] = useState<any[]>([]);
  const [err, setErr] = useState("");
  const [name, setName] = useState("");
  const load = async () => {
    const r = await safe(api.pipelines());
    if (r.error) { setErr(r.error); return; }
    setRows(r.data?.data || []);
  };
  useEffect(() => { load(); }, []);
  const create = async () => {
    if (!name.trim()) return;
    await safe(api.createPipeline(name.trim(), `name: ${name.trim()}`));
    setName("");
    load();
  };
  return (
    <div>
      <PageHead eyebrow="Build" title="Pipelines" lede="Declarative specs in, validated artifacts out. Every run is idempotent and reproducible." />
      <div className="card reveal d1" style={{ marginBottom: 16, display: "flex", gap: 10, flexWrap: "wrap" }}>
        <input className="input" style={{ maxWidth: 320 }} placeholder="New pipeline name…" value={name}
          onChange={e => setName(e.target.value)} onKeyDown={e => e.key === "Enter" && create()} aria-label="New pipeline name" />
        <button className="btn btn-primary" onClick={create}>Create draft</button>
        <Link href="/builder" className="btn btn-quiet" style={{ textDecoration: "none" }}>Open builder</Link>
      </div>
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (
        <div className="reveal d2">
          <DataTable
            columns={[
              { key: "name", label: "Pipeline", render: r => <b>{r.name}</b> },
              { key: "version", label: "Version", num: true, render: r => <span className="mono">v{r.version ?? 1}</span> },
              { key: "state", label: "State", render: r => <Badge tone={stateTone(r.state || "DRAFT")}>{r.state || "DRAFT"}</Badge> },
              { key: "go", label: "", render: r => <Link href={`/runs?run=${r.id}`} className="link-more">Runs →</Link> },
            ]}
            rows={rows} empty="No pipelines yet — create your first draft above." />
        </div>
      )}
      <div className="grid two" style={{ marginTop: 16 }}>
        <Card title="How Atlas runs" sub="The durable path" delay={3}>
          <div className="timeline">
            {[["Plan", "AI proposes a typed pipeline artifact"], ["Validate", "SQL, schema, policy, cost and dry-run gates"], ["Execute", "Temporal workflow with retries and checkpoints"], ["Verify", "Reconciliation before anything is published"]].map(([t, d]) => (
              <div className="tl-item" key={t}><div className="tl-time">{t}</div><div style={{ fontSize: 14 }}>{d}</div></div>
            ))}
          </div>
        </Card>
        <Card title="Guarantees" sub="What you can rely on" delay={4}>
          <dl className="kv">
            <dt>Idempotent</dt><dd>Same key, same result — never silent duplicates.</dd>
            <dt>Durable</dt><dd>Workers can crash; the workflow resumes.</dd>
            <dt>Explainable</dt><dd>Every number links to evidence.</dd>
            <dt>Safe</dt><dd>Destructive steps need human approval.</dd>
          </dl>
        </Card>
      </div>
    </div>
  );
}
