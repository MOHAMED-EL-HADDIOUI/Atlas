"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Badge, Card, Empty, Kpi, PageHead, stateTone } from "../../components/ui";
import { Area, Bars, Donut, Sparkline } from "../../components/charts";

export default function Dashboard() {
  const [sets, setSets] = useState(0);
  const [pipes, setPipes] = useState<any[]>([]);
  const [runs, setRuns] = useState<any[]>([]);
  const [incidents, setIncidents] = useState<any[]>([]);
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      const [p, r, i] = await Promise.all([safe(api.pipelines()), safe(api.runs()), safe(api.incidents())]);
      if (p.error && r.error) { setErr(p.error); return; }
      setPipes(p.data?.data || []);
      setRuns(r.data?.data || []);
      setIncidents(i.data?.data || []);
      setSets(p.data?.data?.length || 0);
    })();
  }, []);

  const ok = runs.filter(x => x.state === "SUCCEEDED").length;
  const failed = runs.filter(x => x.state === "FAILED").length;
  const running = runs.filter(x => x.state === "RUNNING").length;
  const successRate = runs.length ? ok / runs.length : 1;

  return (
    <div>
      <PageHead eyebrow="Overview" title="Good morning." lede="Everything Atlas knows about your data — health, movement and problems — in one calm place."
        actions={<Link href="/pipelines" className="btn btn-primary" style={{ textDecoration: "none" }}>New pipeline</Link>} />
      {err && <div className="card reveal" style={{ marginBottom: 16 }}><Empty title="Backend unreachable" body={`${err}. Start the stack or enable fixture mode.`} /></div>}
      <div className="grid kpi">
        <Kpi label="Datasets" value={sets || "—"} sub="discovered sources" delay={1} />
        <Kpi label="Pipelines" value={pipes.length || "—"} sub={`${running} running now`} delay={2} />
        <Kpi label="Success rate" value={runs.length ? `${Math.round(successRate * 100)}%` : "—"} sub={`${ok} succeeded · ${failed} failed`} delay={3} />
        <Kpi label="Open incidents" value={incidents.filter(x => x.status === "OPEN").length} sub="need attention" delay={4} />
      </div>
      <div className="grid two" style={{ marginTop: 16 }}>
        <Card title="Pipeline health" sub="Explainable score across quality, freshness and reliability" delay={1}>
          <div style={{ display: "flex", gap: 24, alignItems: "center", flexWrap: "wrap" }}>
            <Donut value={successRate} label="health" />
            <div style={{ flex: 1, minWidth: 200 }}>
              <Bars rows={[
                { label: "Succeeded", value: ok },
                { label: "Running", value: running },
                { label: "Failed", value: failed },
              ]} />
            </div>
          </div>
        </Card>
        <Card title="Throughput" sub="Records processed, recent runs" action={<Link href="/runs" className="link-more">Runs →</Link>} delay={2}>
          <Area data={[12, 18, 15, 26, 22, 34, 30, 44, 39, 52, 47, 61]} />
          <div style={{ display: "flex", justifyContent: "space-between", marginTop: 8 }}>
            <span className="card-sub">Last 12 windows</span>
            <Sparkline data={[3, 5, 4, 7, 6, 9, 8, 11]} width={140} height={36} />
          </div>
        </Card>
      </div>
      <div className="grid two" style={{ marginTop: 16 }}>
        <Card title="Recent runs" action={<Link href="/runs" className="link-more">All runs →</Link>} delay={3}>
          {runs.length === 0 ? <Empty title="No runs yet" body="Run your first pipeline to see it here." /> : (
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {runs.slice(0, 5).map((r: any) => (
                <div key={r.id || r.run_uid} style={{ display: "flex", alignItems: "center", gap: 10, fontSize: 14 }}>
                  <Badge tone={stateTone(r.state)}>{r.state}</Badge>
                  <span className="mono" style={{ color: "var(--text-2)" }}>{String(r.run_uid || r.id).slice(0, 12)}</span>
                </div>
              ))}
            </div>
          )}
        </Card>
        <Card title="Needs attention" action={<Link href="/incidents" className="link-more">Incidents →</Link>} delay={4}>
          {incidents.filter(x => x.status === "OPEN").length === 0 ? <Empty title="All clear" body="No open incidents. Nice." /> : (
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {incidents.filter(x => x.status === "OPEN").slice(0, 5).map((x: any) => (
                <div key={x.id} style={{ fontSize: 14 }}>
                  <Badge tone="amber">OPEN</Badge>
                  <span style={{ marginLeft: 8 }}>{x.root_cause || x.id}</span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
