"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, PageHead } from "../../components/ui";
import { DataTable } from "../../components/DataTable";

export default function Connections() {
  const [rows, setRows] = useState<any[]>([]);
  const [err, setErr] = useState("");
  const [name, setName] = useState("");
  const [type, setType] = useState("postgres");
  const load = async () => {
    const r = await safe(api.connections());
    if (r.error) { setErr(r.error); return; }
    setRows(r.data?.data || []);
  };
  useEffect(() => { load(); }, []);
  const create = async () => {
    if (!name.trim()) return;
    await safe(api.createConnection(type, name.trim()));
    setName("");
    load();
  };
  return (
    <div>
      <PageHead eyebrow="Build" title="Connections" lede="Credentials live in Vault. Atlas stores only a reference — never the secret." />
      <div className="card reveal d1" style={{ marginBottom: 16, display: "flex", gap: 10, flexWrap: "wrap" }}>
        <select className="select" style={{ maxWidth: 200 }} value={type} onChange={e => setType(e.target.value)} aria-label="Connection type">
          <option value="postgres">PostgreSQL</option>
          <option value="mysql">MySQL</option>
          <option value="kafka">Kafka</option>
          <option value="rest">REST API</option>
          <option value="s3">S3 / MinIO</option>
        </select>
        <input className="input" style={{ maxWidth: 260 }} placeholder="Connection name…" value={name}
          onChange={e => setName(e.target.value)} onKeyDown={e => e.key === "Enter" && create()} aria-label="Connection name" />
        <button className="btn btn-primary" onClick={create}>Connect</button>
      </div>
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (
        <Card title={`${rows.length} connection(s)`} sub="secret_ref only — values stay in Vault" delay={2}>
          <DataTable
            columns={[
              { key: "name", label: "Name", render: r => <b>{r.name}</b> },
              { key: "type", label: "Type", render: r => <Badge tone="blue">{r.type}</Badge> },
              { key: "secret_ref", label: "Secret", mono: true, render: r => <span style={{ color: "var(--text-3)" }}>{r.secret_ref || "vault:…"}</span> },
            ]}
            rows={rows} empty="No connections yet." />
        </Card>
      )}
    </div>
  );
}
