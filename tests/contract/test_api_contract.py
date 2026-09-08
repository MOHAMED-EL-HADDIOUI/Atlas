import yaml
def test_openapi_has_routes():
    spec = open("apps/api/openapi.yaml").read()
    for r in ["/connections", "/pipelines", "/lineage", "/ai/analyze"]:
        assert r in spec
