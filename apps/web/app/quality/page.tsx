"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, PageHead, stateTone } from "../../components/ui";
import { Bars, Donut } from "../../components/charts";
import { DataTable } from "../../components/DataTable";

export default function Quality() {
  const [sets, setSets] = useState<any[]>([]);
  const [sel, setSel] = useState("");
  const [rep, setRep] = useState<any>(null);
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
      const r = await safe(api.quality(sel));
      if (!r.error) setRep(r.data);
    })();
  }, [sel]);
  const rows = rep?.data || [];
  const latest = rows[0];
  const score = latest?.score ?? null;
  return (
    <div>
      <PageHead eyebrow="Observe" title="Data quality" lede="Deterministic rules, explainable scores. AI suggests — the engine decides." />
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (<>
        <div className="card reveal d1" style={{ marginBottom: 16, display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <label htmlFor="ds" style={{ fontWeight: 600, fontSize: 14 }}>Dataset</label>
          <select id="ds" className="select" style={{ maxWidth: 320 }} value={sel} onChange={e => setSel(e.target.value)}>
            {sets.map((d: any) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </div>
        <div className="grid two">
          <Card title="Overall score" sub="Weighted across completeness, uniqueness, validity, freshness" delay={2}>
            <div style={{ display: "flex", gap: 20, alignItems: "center" }}>
              <Donut value={score ?? 0} label="quality" />
              <p className="card-sub" style={{ maxWidth: 260 }}>
                {score === null ? "No runs recorded for this dataset yet." : `Latest run scored ${Math.round(score * 100)} / 100.`}
              </p>
            </div>
          </Card>
          <Card title="Dimensions" sub="Where the score comes from" delay={3}>
            {latest?.details ? <Bars rows={Object.entries(latest.details).filter(([k]) => typeof (latest.details as any)[k] === "number").slice(0, 6).map(([k, v]) => ({ label: k, value: Math.round((v as number) * 100), max: 100 }))} />
              : <Empty title="No breakdown yet" body="Run a quality check to see dimensions." />}
          </Card>
        </div>
        <div style={{ marginTop: 16 }} className="reveal d4">
          <DataTable
            columns={[
              { key: "created_at", label: "Run", render: r => <span className="mono">{String(r.created_at || "").slice(0, 19).replace("T", " ")}</span> },
              { key: "score", label: "Score", num: true, render: r => <b className="num">{r.score}</b> },
              { key: "state", label: "State", render: r => <Badge tone={stateTone(r.score >= 0.9 ? "SUCCEEDED" : r.score >= 0.7 ? "WARN" : "FAILED")}>{r.score >= 0.9 ? "Healthy" : r.score >= 0.7 ? "Watch" : "Failing"}</Badge> },
            ]}
            rows={rows} empty="No quality runs yet." />
        </div>
      </>)}
    </div>
  );
}
