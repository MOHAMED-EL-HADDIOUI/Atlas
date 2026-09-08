// Single-weight inline SVG icon set (1.5px stroke, 24 viewBox) — one family, one style.
import React from "react";

function base(path: React.ReactNode, filled = false) {
  return function Icon({ size = 18 }: { size?: number }) {
    return (
      <svg width={size} height={size} viewBox="0 0 24 24" fill={filled ? "currentColor" : "none"}
        stroke="currentColor" strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        {path}
      </svg>
    );
  };
}

export const I = {
  grid: base(<><rect x="3" y="3" width="7" height="7" rx="1.5" /><rect x="14" y="3" width="7" height="7" rx="1.5" /><rect x="3" y="14" width="7" height="7" rx="1.5" /><rect x="14" y="14" width="7" height="7" rx="1.5" /></>),
  db: base(<><ellipse cx="12" cy="5" rx="8" ry="3" /><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5" /><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3" /></>),
  plug: base(<><path d="M9 7V3M15 7V3M7 7h10v5a5 5 0 0 1-10 0V7Z" /><path d="M12 17v4" /></>),
  layers: base(<><path d="m12 3 9 5-9 5-9-5 9-5Z" /><path d="m3 13 9 5 9-5" /></>),
  pipe: base(<><path d="M4 6h9M4 12h13M4 18h7" /><circle cx="18" cy="6" r="2.2" /><circle cx="20" cy="18" r="2.2" /></>),
  check: base(<><path d="m4 12.5 5 5L20 6.5" /></>),
  alert: base(<><path d="M12 3 2.5 20h19L12 3Z" /><path d="M12 9.5V14M12 17.2v.3" /></>),
  branch: base(<><circle cx="6" cy="6" r="2.4" /><circle cx="6" cy="18" r="2.4" /><circle cx="18" cy="12" r="2.4" /><path d="M6 8.5v7M8 7c4 0 3 4 7.5 4.5" /></>),
  spark: base(<><path d="M12 2v6m0 8v6M2 12h6m8 0h6" /><circle cx="12" cy="12" r="3.2" /></>),
  clock: base(<><circle cx="12" cy="12" r="8.5" /><path d="M12 7.5V12l3 2" /></>),
  gear: base(<><circle cx="12" cy="12" r="3" /><path d="M19 12a7 7 0 0 0-.14-1.4l2-1.55-2-3.46-2.35.94A7 7 0 0 0 14 5.3L13.7 3h-3.4L10 5.3a7 7 0 0 0-2.5 1.23l-2.35-.94-2 3.46 2 1.55a7 7 0 0 0 0 2.8l-2 1.55 2 3.46 2.35-.94a7 7 0 0 0 2.5 1.23l.3 2.3h3.4l.3-2.3a7 7 0 0 0 2.5-1.23l2.35.94 2-3.46-2-1.55c.1-.45.14-.92.14-1.4Z" /></>),
  doc: base(<><path d="M6 2.5h8L19 8v13.5H6V2.5Z" /><path d="M13.5 2.5V8H19" /></>),
  search: base(<><circle cx="11" cy="11" r="7" /><path d="m20 20-3.8-3.8" /></>),
  sun: base(<><circle cx="12" cy="12" r="4" /><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5 5l1.8 1.8M17.2 17.2 19 19M19 5l-1.8 1.8M6.8 17.2 5 19" /></>),
  moon: base(<><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5Z" /></>),
  menu: base(<><path d="M4 7h16M4 12h16M4 17h16" /></>),
  play: base(<><path d="M7 4.5v15l12-7.5-12-7.5Z" /></>),
  x: base(<><path d="M6 6l12 12M18 6 6 18" /></>),
  arrow: base(<><path d="M5 12h14m-6-6 6 6-6 6" /></>),
  shield: base(<><path d="M12 2.5 4.5 5.5v6c0 5 3.2 8.3 7.5 10 4.3-1.7 7.5-5 7.5-10v-6L12 2.5Z" /><path d="m9 11.5 2.2 2.2L15.5 9.5" /></>),
  chart: base(<><path d="M4 20V4" /><path d="M4 20h16" /><path d="M8 16v-5m4 5V8m4 8v-3" /></>),
  table: base(<><rect x="3.5" y="5" width="17" height="14" rx="1.5" /><path d="M3.5 10h17M9.5 10v9" /></>),
};
