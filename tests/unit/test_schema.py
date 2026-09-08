from services.schema.infer import infer_schema, diff_schemas
import polars as pl
def test_diff():
    a=infer_schema(pl.DataFrame({"x":[1]})); b=infer_schema(pl.DataFrame({"x":["s"],"y":[1]}))
    d=diff_schemas(a,b)
    assert d["breaking"] and any(c["type"]=="TYPE_CHANGED" for c in d["changes"])
