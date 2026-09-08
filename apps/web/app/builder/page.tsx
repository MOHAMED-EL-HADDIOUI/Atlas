"use client";
import { useState } from "react";
import { api, safe } from "../../lib/api";
import { Card, PageHead } from "../../components/ui";

const ENGINES = [
  { id: "duckdb", t: "DuckDB / Polars", d: "Small and interactive — instant previews." },
  { id: "spark", t: "Spark", d: "Large batch, heavy joins and aggregations." },
  { id: "flink", t: "Flink", d: "Real-time, stateful event processing." },
  { id: "trino", t: "Trino", d: "Federated SQL across the lakehouse." },
];

export default function Builder() {
  const [name, setName] = useState("orders_pipeline");
  const [engine, setEngine] = useState("duckdb");
  const [out, setOut] = useState("");
  const [busy, setBusy] = useState(false);
  const create = async () => {
    setBusy(true);
    const spec = `name: ${name}\nengine: ${engine}\nquality:\n  - not_null: customer_id\n`;
    const r = await safe(api.createPipeline(name, spec));
    setBusy(false);
    setOut(r.error ? `Error: ${r.error}` : `Draft created: ${(r.data as any)?.id || "ok"} — human review before any run.`);
  };
  return (
    <div style={{ maxWidth: 760 }}>
      <PageHead eyebrow="Build" title="Pipeline builder" lede="Describe what you want. Atlas drafts the spec, validates it, and asks before running anything." />
      <Card title="New pipeline" delay={1}>
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div>
            <label htmlFor="bn" style={{ fontWeight: 600, fontSize: 14, display: "block", marginBottom: 6 }}>Name</label>
            <input id="bn" className="input mono" value={name} onChange={e => setName(e.target.value)} />
          </div>
          <div>
            <p style={{ fontWeight: 600, fontSize: 14, margin: "0 0 8px" }}>Engine <span style={{ fontWeight: 400, color: "var(--text-2)" }}>— Atlas advises, you decide</span></p>
            <div className="grid" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))" }}>
              {ENGINES.map(e => (
                <button key={e.id} onClick={() => setEngine(e.id)}
                  style={{
                    textAlign: "left", padding: 14, borderRadius: "var(--r-md)", cursor: "pointer",
                    border: engine === e.id ? "2px solid var(--accent)" : "1px solid var(--border)",
                    background: engine === e.id ? "var(--accent-soft)" : "var(--card)",
                    transition: "transform 100ms ease-out",
                  }}
                  onMouseDown={ev => (ev.currentTarget.style.transform = "scale(0.97)")}
                  onMouseUp={ev => (ev.currentTarget.style.transform = "")}
                  aria-pressed={engine === e.id}>
                  <b style={{ fontSize: 14 }}>{e.t}</b>
                  <p className="card-sub" style={{ marginTop: 4 }}>{e.d}</p>
                </button>
              ))}
            </div>
          </div>
          <div><button className="btn btn-primary" onClick={create} disabled={busy}>{busy ? "Drafting…" : "Create draft"}</button></div>
          {out && <div className="evidence mono">{out}</div>}
        </div>
      </Card>
    </div>
  );
}
