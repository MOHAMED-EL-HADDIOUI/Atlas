"""OpenLineage-compatible lineage graph. Every edge has provenance; never invent lineage."""
from __future__ import annotations
class Graph:
    def __init__(self): self.nodes={}; self.edges=[]
    def node(self, id, kind, meta=None): self.nodes[id]={"kind":kind,** (meta or {})}
    def edge(self, src, dst, kind, run_id, meta=None):
        assert src in self.nodes and dst in self.nodes, "unknown node"
        self.edges.append({"src":src,"dst":dst,"kind":kind,"run_id":run_id,** (meta or {})})
    def upstream(self, id):
        seen=set(); stack=[id]
        while stack:
            n=stack.pop()
            for e in self.edges:
                if e["dst"]==n and e["src"] not in seen: seen.add(e["src"]); stack.append(e["src"])
        return sorted(seen)
    def downstream(self, id):
        seen=set(); stack=[id]
        while stack:
            n=stack.pop()
            for e in self.edges:
                if e["src"]==n and e["dst"] not in seen: seen.add(e["dst"]); stack.append(e["dst"])
        return sorted(seen)
    def impact(self, changed):
        d=self.downstream(changed)
        return {"affected":d,"risk":"HIGH" if len(d)>3 else ("MEDIUM" if d else "LOW")}
    def openlineage(self, run_id):
        return {"run":{"runId":run_id},"jobs":[{"edges":self.edges}]}
