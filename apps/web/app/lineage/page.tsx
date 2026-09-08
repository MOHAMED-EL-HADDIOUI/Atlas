"use client";
import { useEffect, useState } from "react";
import { api, safe } from "../../lib/api";
import { Card, Empty, PageHead } from "../../components/ui";

type Edge = { src: string; dst: string; kind: string };

function Graph({ edges }: { edges: Edge[] }) {
  const nodes = Array.from(new Set(edges.flatMap(e => [e.src, e.dst])));
  const W = 720, rowH = 64, top = 30;
  const pos = new Map(nodes.map((n, i) => [n, { x: 60 + (i % 3) * 220, y: top + Math.floor(i / 3) * rowH }]));
  const H = Math.max(220, top * 2 + Math.ceil(nodes.length / 3) * rowH);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: "auto", display: "block" }} role="img" aria-label="Lineage graph">
      {edges.map((e, i) => {
        const a = pos.get(e.src)!, b = pos.get(e.dst)!;
        const mx = (a.x + b.x) / 2;
        return <path key={i} d={`M${a.x},${a.y} C${mx},${a.y} ${mx},${b.y} ${b.x},${b.y}`} fill="none" stroke="var(--accent)" strokeWidth={1.6} opacity={0.7} />;
      })}
      {nodes.map(n => {
        const p = pos.get(n)!;
        return (
          <g key={n}>
            <rect x={p.x - 92} y={p.y - 20} width={184} height={40} rx={12} fill="var(--card)" stroke="var(--border-strong)" />
            <text x={p.x} y={p.y + 1} textAnchor="middle" fontSize={12.5} fontWeight={600} fill="var(--text)">{n.length > 24 ? n.slice(0, 23) + "…" : n}</text>
          </g>
        );
      })}
    </svg>
  );
}

export default function Lineage() {
  const [edges, setEdges] = useState<Edge[]>([]);
  const [node, setNode] = useState("");
  const [err, setErr] = useState("");
  const load = async (n?: string) => {
    const r = await safe(api.lineage(n || undefined));
    if (r.error) { setErr(r.error); return; }
    setEdges(r.data?.edges || []);
  };
  useEffect(() => { load(); }, []);
  return (
    <div>
      <PageHead eyebrow="Understand" title="Lineage" lede="Provenance-required edges only. Atlas never invents relationships — every line was observed in a real run." />
      <div className="card reveal d1" style={{ marginBottom: 16, display: "flex", gap: 10, flexWrap: "wrap" }}>
        <input className="input" style={{ maxWidth: 340 }} placeholder="Focus on a node, e.g. silver.orders" value={node}
          onChange={e => setNode(e.target.value)} onKeyDown={e => e.key === "Enter" && load(node)} aria-label="Focus lineage on node" />
        <button className="btn btn-quiet" onClick={() => load(node)}>Trace</button>
        <button className="btn btn-ghost" onClick={() => { setNode(""); load(); }}>Reset</button>
      </div>
      {err ? <div className="card"><Empty title="Backend unreachable" body={err} /></div> : (
        <Card title={`${edges.length} edges`} sub="Upstream left, downstream right" delay={2}>
          {edges.length === 0 ? <Empty title="No lineage yet" body="Run a pipeline to grow the graph." /> : <Graph edges={edges} />}
        </Card>
      )}
    </div>
  );
}
