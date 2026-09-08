"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, PageHead, stateTone } from "../../components/ui";
import { DataTable } from "../../components/DataTable";
import { RunTracker } from "../../components/RunTracker";

export default function Runs() {
  const [rows, setRows] = useState<any[]>([]);
  const [err, setErr] = useState("");
  useEffect(() => {
    (async () => {
      const r = await safe(api.runs());
      if (r.error) { setErr(r.error); return; }
      setRows(r.data?.data || []);
    })();
  }, []);
  return (
    <div>
      <PageHead eyebrow="Build" title="Runs" lede="Live execution state. Watch progress as it happens — every update comes from the backend." />
      <div className="grid two">
        <div className="reveal d1">
          {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (
            <DataTable
              columns={[
                { key: "run_uid", label: "Run", mono: true, render: r => String(r.run_uid || r.id).slice(0, 14) },
                { key: "state", label: "State", render: r => <Badge tone={stateTone(r.state)}>{r.state}</Badge> },
                { key: "attempt", label: "Attempt", num: true, render: r => r.attempt ?? 1 },
              ]}
              rows={rows} empty="No runs yet." />
          )}
        </div>
        <Card title="Live feed" sub="Server-sent events, polling fallback" delay={2}>
          <RunTracker />
        </Card>
      </div>
    </div>
  );
}
