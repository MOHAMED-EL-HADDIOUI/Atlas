"use client";
// Real-time run tracker (§27): SSE from /events/stream, polling fallback.
import { useEffect, useState } from "react";
import { api } from "../lib/api";

export function RunTracker() {
  const [events, setEvents] = useState<string[]>([]);
  useEffect(() => {
    let es: EventSource | null = null;
    let closed = false;
    try {
      es = new EventSource(api.streamUrl());
      es.onmessage = (m) => { if (!closed) setEvents((e) => [...e.slice(-19), m.data]); };
      es.onerror = () => { es?.close(); };
    } catch { /* SSE unavailable */ }
    const t = setInterval(async () => {
      if (closed) return;
      try {
        const r: any = await api.runs();
        const n = r?.data?.length ?? 0;
        setEvents((e) => [...e.slice(-19), `${new Date().toLocaleTimeString()} · ${n} run(s) tracked`]);
      } catch { /* backend down */ }
    }, 15000);
    return () => { closed = true; es?.close(); clearInterval(t); };
  }, []);
  if (!events.length) return <p className="card-sub">Waiting for live updates…</p>;
  return (
    <ul style={{ listStyle: "none", margin: 0, padding: 0, display: "flex", flexDirection: "column", gap: 8 }}>
      {events.map((e, i) => <li key={i} className="evidence mono" style={{ fontSize: 12.5 }}>{e}</li>)}
    </ul>
  );
}
