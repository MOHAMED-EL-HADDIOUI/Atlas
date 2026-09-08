"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import React, { useEffect, useState } from "react";
import { I } from "./icons";

const NAV: { section: string; items: { href: string; label: string; icon: () => JSX.Element }[] }[] = [
  { section: "Observe", items: [
    { href: "/dashboard", label: "Dashboard", icon: I.grid },
    { href: "/datasets", label: "Datasets", icon: I.db },
    { href: "/profiler", label: "Profiler", icon: I.chart },
    { href: "/schema", label: "Schema", icon: I.table },
    { href: "/quality", label: "Quality", icon: I.check },
  ]},
  { section: "Build", items: [
    { href: "/sources", label: "Sources", icon: I.plug },
    { href: "/connections", label: "Connections", icon: I.layers },
    { href: "/pipelines", label: "Pipelines", icon: I.pipe },
    { href: "/builder", label: "Builder", icon: I.spark },
    { href: "/runs", label: "Runs", icon: I.clock },
  ]},
  { section: "Understand", items: [
    { href: "/lineage", label: "Lineage", icon: I.branch },
    { href: "/incidents", label: "Incidents", icon: I.alert },
    { href: "/copilot", label: "AI Copilot", icon: I.spark },
  ]},
  { section: "Manage", items: [
    { href: "/audit", label: "Audit", icon: I.doc },
    { href: "/settings", label: "Settings", icon: I.gear },
  ]},
];

function ThemeButton() {
  const [dark, setDark] = useState(false);
  useEffect(() => setDark(document.documentElement.classList.contains("dark")), []);
  return (
    <button className="theme-btn" aria-label={dark ? "Switch to light mode" : "Switch to dark mode"}
      onClick={() => {
        const d = document.documentElement.classList.toggle("dark");
        setDark(d);
        try { localStorage.setItem("atlas-theme", d ? "dark" : "light"); } catch {}
      }}>
      {dark ? <I.sun size={16} /> : <I.moon size={16} />}
    </button>
  );
}

export function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const [live, setLive] = useState<boolean | null>(null);
  useEffect(() => {
    let dead = false;
    (async () => {
      try {
        const base = process.env.NEXT_PUBLIC_API_URL ?? "/api";
        const r = await fetch(`${base}/health`, { cache: "no-store" });
        if (!dead) setLive(r.ok);
      } catch { if (!dead) setLive(false); }
    })();
    return () => { dead = true; };
  }, [path]);
  const crumb = path === "/" ? "Overview" : path.slice(1).split("/").map(s => s[0].toUpperCase() + s.slice(1)).join(" / ");
  return (
    <div className="shell">
      <aside className={`sidebar${open ? " open" : ""}`}>
        <Link href="/" style={{ textDecoration: "none", color: "inherit" }} onClick={() => setOpen(false)}>
          <div className="brand"><span className="brand-mark" /><span><span className="brand-name">Atlas</span><br /><span className="brand-sub">DATA PLATFORM</span></span></div>
        </Link>
        <nav aria-label="Primary">
          {NAV.map(s => (
            <div key={s.section}>
              <div className="nav-label">{s.section}</div>
              {s.items.map(it => {
                const Icon = it.icon;
                const active = path === it.href || (it.href === "/dashboard" && path === "/");
                return (
                  <Link key={it.href} href={it.href} onClick={() => setOpen(false)}
                    className={`nav-item${active ? " active" : ""}`} aria-current={active ? "page" : undefined}>
                    <Icon size={17} />{it.label}
                  </Link>
                );
              })}
            </div>
          ))}
        </nav>
        <div className="sidebar-foot">
          <span className="live-pill"><span className={`dot${live === false ? " down" : ""}`} />{live === null ? "Checking" : live ? "Live" : "Offline"}</span>
          <ThemeButton />
        </div>
      </aside>
      <div className="main">
        <header className="topbar"><div className="topbar-in">
          <button className="theme-btn menu-btn" aria-label="Open navigation" onClick={() => setOpen(o => !o)}><I.menu size={16} /></button>
          <span className="crumbs">Atlas / <b>{crumb}</b></span>
          <span className="topbar-spacer" />
          <Link href="/copilot" className="btn btn-quiet" style={{ textDecoration: "none" }}>Ask Atlas</Link>
        </div></header>
        <main className="content">{children}</main>
      </div>
    </div>
  );
}
