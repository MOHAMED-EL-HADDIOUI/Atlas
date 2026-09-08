"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Card, Empty, Kpi, PageHead } from "../../components/ui";
import { Bars } from "../../components/charts";

export default function Profiler() {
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
      const [q, s] = await Promise.all([safe(api.quality(sel)), safe(api.schema(sel))]);
      if (!q.error || !s.error) setRep({ q: q.data, s: s.data });
    })();
  }, [sel]);
  const cols = rep?.s?.columns || [];
  const topNulls = [...cols].sort((a, b) => (b.null_ratio || 0) - (a.null_ratio || 0)).slice(0, 6);
  return (
    <div>
      <PageHead eyebrow="Observe" title="Profiler" lede="Distributions, nulls and patterns — sampled smartly, never wastefully scanned." />
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (<>
        <div className="card reveal d1" style={{ marginBottom: 16, display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <label htmlFor="ps" style={{ fontWeight: 600, fontSize: 14 }}>Dataset</label>
          <select id="ps" className="select" style={{ maxWidth: 320 }} value={sel} onChange={e => setSel(e.target.value)}>
            {sets.map((d: any) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </div>
        <div className="grid kpi" style={{ marginBottom: 16 }}>
          <Kpi label="Columns" value={cols.length || "—"} delay={1} />
          <Kpi label="Quality score" value={rep?.q?.data?.[0]?.score ?? "—"} delay={2} />
          <Kpi label="Null-heavy cols" value={topNulls.filter(c => (c.null_ratio || 0) > 0.05).length} sub="above 5% nulls" delay={3} />
        </div>
        <Card title="Highest null ratios" sub="Where to look first" delay={2}>
          {topNulls.length === 0 ? <Empty title="No profile yet" body="Profile this dataset to see column statistics." />
            : <Bars rows={topNulls.map(c => ({ label: c.name, value: Math.round((c.null_ratio || 0) * 100), max: 100 }))} />}
        </Card>
      </>)}
    </div>
  );
}
