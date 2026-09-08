import React from "react";

export function DataTable({ columns, rows, empty = "Nothing here yet." }: {
  columns: { key: string; label: string; render?: (row: any) => React.ReactNode; mono?: boolean; num?: boolean }[];
  rows: any[];
  empty?: string;
}) {
  if (!rows.length) return <p style={{ color: "var(--text-2)", fontSize: 14, padding: "8px 0" }}>{empty}</p>;
  return (
    <div className="table-wrap">
      <table className="data">
        <thead><tr>{columns.map(c => <th key={c.key} style={c.num ? { textAlign: "right" } : undefined}>{c.label}</th>)}</tr></thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {columns.map(c => (
                <td key={c.key} className={`${c.mono ? "mono" : ""} ${c.num ? "num" : ""}`} style={c.num ? { textAlign: "right" } : undefined}>
                  {c.render ? c.render(r) : String(r[c.key] ?? "—")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
