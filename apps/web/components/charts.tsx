"use client";
// Hand-rolled SVG charts (zero deps): sparkline, donut ring, horizontal bars, area.
import React, { useId } from "react";

export function Sparkline({ data, width = 220, height = 56, stroke = "var(--accent)" }: { data: number[]; width?: number; height?: number; stroke?: string }) {
  const id = useId();
  if (!data.length) return null;
  const min = Math.min(...data), max = Math.max(...data), span = max - min || 1;
  const pts = data.map((v, i) => `${(i / (data.length - 1 || 1)) * width},${height - 4 - ((v - min) / span) * (height - 10)}`).join(" ");
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} role="img" aria-label="Trend chart">
      <defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={stroke} stopOpacity="0.25" /><stop offset="1" stopColor={stroke} stopOpacity="0" />
      </linearGradient></defs>
      <polygon points={`0,${height} ${pts} ${width},${height}`} fill={`url(#${id})`} />
      <polyline points={pts} fill="none" stroke={stroke} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function Donut({ value, size = 120, label }: { value: number; size?: number; label?: string }) {
  const r = (size - 14) / 2, c = 2 * Math.PI * r;
  const off = c * (1 - Math.min(Math.max(value, 0), 1));
  return (
    <div style={{ position: "relative", width: size, height: size }}>
      <svg className="ring" width={size} height={size} role="img" aria-label={label || `Score ${Math.round(value * 100)}`}>
        <circle className="ring-bg" cx={size / 2} cy={size / 2} r={r} fill="none" strokeWidth={10} />
        <circle className="ring-fg" cx={size / 2} cy={size / 2} r={r} fill="none" strokeWidth={10}
          strokeDasharray={c} strokeDashoffset={off} />
      </svg>
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
        <b className="num" style={{ fontSize: size / 5, letterSpacing: "-0.02em" }}>{Math.round(value * 100)}</b>
        {label && <span style={{ fontSize: 11, color: "var(--text-2)" }}>{label}</span>}
      </div>
    </div>
  );
}

export function Bars({ rows }: { rows: { label: string; value: number; max?: number }[] }) {
  const max = Math.max(...rows.map(r => r.max ?? r.value), 1);
  return (
    <div role="img" aria-label="Bar comparison">
      {rows.map(r => (
        <div className="bar-row" key={r.label}>
          <span style={{ color: "var(--text-2)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{r.label}</span>
          <span className="bar-track"><span className="bar-fill" style={{ width: `${(r.value / max) * 100}%` }} /></span>
          <b className="num" style={{ textAlign: "right" }}>{r.value.toLocaleString()}</b>
        </div>
      ))}
    </div>
  );
}

export function Area({ data, width = 560, height = 140 }: { data: number[]; width?: number; height?: number }) {
  const id = useId();
  if (!data.length) return null;
  const min = Math.min(...data), span = (Math.max(...data) - min) || 1;
  const pts = data.map((v, i) => `${(i / (data.length - 1 || 1)) * width},${height - 6 - ((v - min) / span) * (height - 16)}`).join(" ");
  return (
    <svg width="100%" viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none" style={{ height, display: "block" }} role="img" aria-label="Volume chart">
      <defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="var(--accent)" stopOpacity="0.3" /><stop offset="1" stopColor="var(--accent)" stopOpacity="0.02" />
      </linearGradient></defs>
      <polygon points={`0,${height} ${pts} ${width},${height}`} fill={`url(#${id})`} />
      <polyline points={pts} fill="none" stroke="var(--accent)" strokeWidth={2} />
    </svg>
  );
}
