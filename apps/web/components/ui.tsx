import React from "react";

export function Card({ title, sub, action, children, hover, pad = true, delay = 0 }: {
  title?: string; sub?: string; action?: React.ReactNode; children: React.ReactNode;
  hover?: boolean; pad?: boolean; delay?: number;
}) {
  const d = delay ? ` d${Math.min(delay, 5)}` : "";
  return (
    <section className={`card${hover ? " hover" : ""} reveal${d}`} style={pad ? undefined : { padding: 0, overflow: "hidden" }}>
      {(title || action) && (
        <div className="card-head" style={pad ? undefined : { padding: "20px 20px 0" }}>
          <div>{title && <h3>{title}</h3>}{sub && <p className="card-sub">{sub}</p>}</div>
          {action}
        </div>
      )}
      {title && !action && sub && null}
      <div style={pad ? undefined : { padding: "0 20px 20px" }}>{children}</div>
    </section>
  );
}

export function Kpi({ label, value, sub, tone = "blue", delay = 0 }: {
  label: string; value: React.ReactNode; sub?: React.ReactNode; tone?: "blue" | "green" | "amber" | "red" | "grey"; delay?: number;
}) {
  return (
    <section className={`card reveal${delay ? ` d${Math.min(delay, 5)}` : ""}`}>
      <p className="card-title">{label}</p>
      <p className="card-big num">{value}</p>
      {sub && <p className="card-sub">{sub}</p>}
    </section>
  );
}

export function Badge({ tone = "grey", children }: { tone?: "green" | "amber" | "red" | "blue" | "grey"; children: React.ReactNode }) {
  return <span className={`badge ${tone}`}><span className="sdot" />{children}</span>;
}

export function stateTone(s: string): "green" | "amber" | "red" | "blue" | "grey" {
  const v = s.toUpperCase();
  if (["SUCCEEDED", "HEALTHY", "PASS", "OPEN_OK", "READY", "LIVE", "DONE"].includes(v)) return "green";
  if (["RUNNING", "STARTING", "VALIDATING", "PLANNED", "INFO"].includes(v)) return "blue";
  if (["FAILED", "ERROR", "DOWN", "BLOCKED", "CRITICAL", "OPEN"].includes(v)) return v === "OPEN" ? "amber" : "red";
  if (["PAUSED", "RETRYING", "WARN", "PENDING", "DRAFT"].includes(v)) return "amber";
  return "grey";
}

export function PageHead({ eyebrow, title, lede, actions }: { eyebrow?: string; title: string; lede?: string; actions?: React.ReactNode }) {
  return (
    <div className="reveal" style={{ marginBottom: 22 }}>
      {eyebrow && <p className="eyebrow">{eyebrow}</p>}
      <div style={{ display: "flex", alignItems: "flex-end", justifyContent: "space-between", gap: 16, flexWrap: "wrap" }}>
        <h1 className="display h1">{title}</h1>
        {actions && <div style={{ display: "flex", gap: 10 }}>{actions}</div>}
      </div>
      {lede && <p className="lede" style={{ marginTop: 10 }}>{lede}</p>}
    </div>
  );
}

export function Empty({ title, body, action }: { title: string; body?: string; action?: React.ReactNode }) {
  return (
    <div className="empty">
      <span className="glyph"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}><ellipse cx="12" cy="5" rx="8" ry="3" /><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5" /></svg></span>
      <p style={{ fontWeight: 700, color: "var(--text)", margin: "0 0 4px" }}>{title}</p>
      {body && <p style={{ margin: "0 0 14px" }}>{body}</p>}
      {action}
    </div>
  );
}
