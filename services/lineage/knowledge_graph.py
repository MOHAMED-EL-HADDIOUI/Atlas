"""Atlas metadata graph: Source/Dataset/Table/Column/Pipeline/Job/Transformation/QualityRule/Incident/Dashboard/Model/Agent."""
NODES = ["Source","Dataset","Table","Column","Pipeline","Job","Transformation","QualityRule","Incident","Dashboard","Model","Agent"]
EDGES = ["CONTAINS","PRODUCES","CONSUMES","TRANSFORMS","DEPENDS_ON","DERIVES_FROM","VALIDATED_BY","OWNED_BY","AFFECTS"]
class KG:
    def __init__(self): self.n = {}; self.e = []
    def add(self, id, kind, **m):
        assert kind in NODES; self.n[id] = {"kind": kind, **m}
    def link(self, a, b, rel):
        assert rel in EDGES and a in self.n and b in self.n; self.e.append((a, b, rel))
