"use client";
import { useState } from "react";
import { api, safe } from "../../lib/api";
import { PageHead } from "../../components/ui";

const HINTS = [
  "Why is the orders pipeline failing?",
  "What changed in the customer schema?",
  "Which datasets depend on customer.email?",
  "Which columns contain possible PII?",
  "Why did yesterday's quality score drop?",
];

export default function Copilot() {
  const [q, setQ] = useState("");
  const [log, setLog] = useState<{ q: string; a: string; ev: any[] }[]>([]);
  const [busy, setBusy] = useState(false);
  const ask = async (text: string) => {
    const query = text.trim();
    if (!query || busy) return;
    setQ("");
    setBusy(true);
    const r = await safe(api.aiAnalyze(query));
    setBusy(false);
    if (r.error) {
      setLog(l => [...l, { q: query, a: `I couldn't reach the backend (${r.error}). Is the stack running?`, ev: [] }]);
      return;
    }
    setLog(l => [...l, { q: query, a: r.data?.answer || "No answer.", ev: r.data?.evidence || [] }]);
  };
  return (
    <div style={{ maxWidth: 780 }}>
      <PageHead eyebrow="Understand" title="AI Copilot" lede="Evidence first. Every answer traces to stored runs, scores and diffs — never hallucinated metadata." />
      <div className="chatbox reveal d1">
        {log.length === 0 && (
          <div className="msg ai">Ask me anything about your pipelines, schemas or quality. I answer with evidence, not vibes.</div>
        )}
        {log.map((m, i) => (
          <div key={i} style={{ display: "contents" }}>
            <div className="msg user">{m.q}</div>
            <div className="msg ai">
              <div>{m.a}</div>
              {m.ev.length > 0 && (
                <div style={{ marginTop: 10 }}>
                  {m.ev.slice(0, 4).map((e: any, j: number) => (
                    <div className="evidence" key={j}>
                      <b>{e.source}</b>{e.dataset ? ` · ${e.dataset}` : ""}{e.metric ? ` · ${e.metric}` : ""}
                      {e.observed !== undefined && <span className="num"> · {String(e.observed)}</span>}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {busy && <div className="msg ai">Thinking with evidence…</div>}
      </div>
      <div className="reveal d2" style={{ display: "flex", gap: 10, marginTop: 14 }}>
        <input className="input" placeholder="Ask about pipelines, schemas, quality…" value={q}
          onChange={e => setQ(e.target.value)} onKeyDown={e => e.key === "Enter" && ask(q)} aria-label="Ask Atlas" />
        <button className="btn btn-primary" onClick={() => ask(q)} disabled={busy}>Ask</button>
      </div>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 12 }}>
        {HINTS.map(h => <button key={h} className="btn btn-quiet" style={{ fontWeight: 500 }} onClick={() => ask(h)}>{h}</button>)}
      </div>
    </div>
  );
}
