// Atlas API client — live backend first; explicit fixture mode only when
// NEXT_PUBLIC_FIXTURES=1 (dev/demo without a backend). Never mock in production.
import { fixtures } from "./fixtures";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "/api";
const FIX = process.env.NEXT_PUBLIC_FIXTURES === "1";

async function req(path: string, init?: RequestInit): Promise<any> {
  if (FIX) return fixtureFor(path, init);
  const r = await fetch(`${BASE}${path}`, { ...init, headers: { "Content-Type": "application/json", ...(init?.headers || {}) } });
  if (!r.ok) throw new Error(`${r.status} ${path}`);
  return r.json();
}

function fixtureFor(path: string, init?: RequestInit): any {
  if (path === "/health") return fixtures.health;
  if (path === "/datasets") return fixtures.datasets;
  if (path.startsWith("/datasets/") && path.endsWith("/quality")) return fixtures.quality();
  if (path === "/connections") return init?.method === "POST" ? { id: "conn-demo", secret_ref: "vault:…" } : { data: [] };
  if (path === "/pipelines") return init?.method === "POST" ? { id: "pipe-draft", state: "DRAFT" } : fixtures.pipelines;
  if (path.includes("/run")) return { run_id: "run_demo", state: "RUNNING" };
  if (path === "/runs") return fixtures.runs;
  if (path.startsWith("/lineage")) return fixtures.lineage;
  if (path === "/incidents") return fixtures.incidents;
  if (path === "/ai/analyze") return { answer: "Demo answer with evidence.", evidence: [] };
  return {};
}

export const api = {
  health: () => req("/health"),
  datasets: () => req("/datasets"),
  dataset: (id: string) => req(`/datasets/${id}`),
  schema: (id: string) => req(`/datasets/${id}/schema`),
  quality: (id: string) => req(`/datasets/${id}/quality`),
  pipelines: () => req("/pipelines"),
  createPipeline: (name: string, spec_yaml: string) => req("/pipelines", { method: "POST", body: JSON.stringify({ name, spec_yaml }) }),
  runPipeline: (id: string, key?: string) => req(`/pipelines/${id}/run`, { method: "POST", headers: key ? { "Idempotency-Key": key } : {}, body: "{}" }),
  runs: () => req("/runs"),
  lineage: (node?: string) => req(node ? `/lineage?node=${encodeURIComponent(node)}` : "/lineage"),
  incidents: () => req("/incidents"),
  connections: () => req("/connections", { headers: { "X-Role": "DATA_ENGINEER" } }),
  createConnection: (type: string, name: string) => req("/connections", { method: "POST", headers: { "X-Role": "DATA_ENGINEER" }, body: JSON.stringify({ type, name, config: {} }) }),
  aiAnalyze: (query: string) => req("/ai/analyze", { method: "POST", body: JSON.stringify({ query }) }),
  streamUrl: () => `${BASE}/events/stream`,
};

/** useLive: client-side fetch hook with loading/error states (Apple: calm, explicit states). */
export async function safe<T>(p: Promise<T>): Promise<{ data?: T; error?: string }> {
  try {
    return { data: await p };
  } catch (e: any) {
    return { error: e?.message || "Backend unreachable" };
  }
}
