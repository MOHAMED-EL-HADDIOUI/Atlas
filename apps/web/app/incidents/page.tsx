"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, PageHead, stateTone } from "../../components/ui";
import { DataTable } from "../../components/DataTable";

export default function Incidents() {
  const [rows, setRows] = useState<any[]>([]);
  const [err, setErr] = useState("");
  useEffect(() => {
    (async () => {
      const r = await safe(api.incidents());
      if (r.error) { setErr(r.error); return; }
      setRows(r.data?.data || []);
    })();
  }, []);
  const open = rows.filter(r => r.status === "OPEN");
  return (
    <div>
      <PageHead eyebrow="Understand" title="Incidents" lede="Failures become investigations: logs, schema, quality and lineage — with a proposed cause, not a shrug." />
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (<>
        <div className="grid kpi" style={{ marginBottom: 16 }}>
          <div className="card reveal d1"><p className="card-title">Open</p><p className="card-big num">{open.length}</p></div>
          <div className="card reveal d2"><p className="card-title">Total</p><p className="card-big num">{rows.length}</p></div>
          <div className="card reveal d3"><p className="card-title">Recovery</p><p className="card-big num">Guided</p><p className="card-sub">retry budget, then human</p></div>
        </div>
        <div className="reveal d2">
          <DataTable
            columns={[
              { key: "status", label: "Status", render: r => <Badge tone={stateTone(r.status)}>{r.status}</Badge> },
              { key: "root_cause", label: "Probable cause", render: r => r.root_cause || <span style={{ color: "var(--text-3)" }}>Under investigation</span> },
              { key: "created_at", label: "Opened", render: r => <span className="mono">{String(r.created_at || "").slice(0, 19).replace("T", " ")}</span> },
            ]}
            rows={rows} empty="No incidents. Enjoy the quiet." />
        </div>
        <Card title="How Atlas heals" sub="Safe actions only, policy-gated everything else" delay={3}>
          <div className="timeline">
            {[["Detect", "Failure, quality drop or schema break raises an incident"], ["Diagnose", "Incident agent reads logs, diffs and lineage"], ["Propose", "Recovery plan with evidence and rollback"], ["Recover", "Auto-apply safe fixes · ask a human for the rest"]].map(([t, d]) => (
              <div className="tl-item" key={t}><div className="tl-time">{t}</div><div style={{ fontSize: 14 }}>{d}</div></div>
            ))}
          </div>
        </Card>
      </>)}
    </div>
  );
}
