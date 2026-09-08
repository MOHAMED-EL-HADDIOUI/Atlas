import Link from "next/link";

const PILLARS = [
  { t: "Understand first", d: "Discovery, profiling and schema inference prove what the data is — before anything moves it." },
  { t: "Propose, then prove", d: "AI suggests pipelines and fixes as typed artifacts. Deterministic validators decide what runs." },
  { t: "Execute durably", d: "Temporal workflows, idempotent runs, quarantine for bad rows. Nothing silently duplicated, nothing silently lost." },
  { t: "Observe everything", d: "Lineage with provenance, quality scores, cost and incidents — one calm surface." },
];

const FLOW = ["Source", "Discover", "Profile", "Quality", "Plan", "Validate", "Execute", "Verify", "Publish"];

export default function Home() {
  return (
    <div>
      <section className="hero reveal">
        <p className="eyebrow">Autonomous Data Engineering</p>
        <h1 className="display h1">Data, <span className="grad-text">understood</span><br />before transformed.</h1>
        <p className="lede" style={{ margin: "18px auto 0" }}>
          Atlas profiles every source, detects quality problems, generates the pipeline,
          validates it, executes it — and shows its work. AI may propose. Deterministic systems decide.
        </p>
        <div className="hero-cta">
          <Link href="/dashboard" className="btn btn-primary" style={{ textDecoration: "none" }}>Open Dashboard</Link>
          <Link href="/copilot" className="btn btn-ghost" style={{ textDecoration: "none" }}>Ask Atlas</Link>
        </div>
        <div className="pipeline-strip" aria-label="Atlas pipeline flow">
          {FLOW.map((s, i) => (
            <span key={s} style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
              <span className="pstage">{s}</span>
              {i < FLOW.length - 1 && <span className="parrow">→</span>}
            </span>
          ))}
        </div>
      </section>
      <section className="pillars">
        {PILLARS.map((p, i) => (
          <div className={`card hover reveal d${i + 1}`} key={p.t}>
            <p className="card-title">0{i + 1}</p>
            <h3 style={{ margin: "0 0 6px", fontSize: 17, letterSpacing: "-0.01em" }}>{p.t}</h3>
            <p className="card-sub">{p.d}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
