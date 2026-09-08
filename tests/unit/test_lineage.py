from services.lineage.graph import Graph
def test_impact():
    g=Graph()
    for n in ["a","b","c"]: g.node(n,"table")
    g.edge("a","b","t","r1"); g.edge("b","c","t","r1")
    assert g.downstream("a")==["b","c"] and g.impact("a")["risk"]=="MEDIUM"
