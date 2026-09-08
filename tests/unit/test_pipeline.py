from services.pipeline.ast import from_spec
from services.pipeline import generators
from services.pipeline.validate import sql_safety
def test_gen():
    ast=from_spec({"pipeline":{"name":"t","source":{"dataset":"b.o"},"sink":{}}})
    assert "SELECT" in generators.to_sql(ast) and sql_safety(generators.to_sql(ast))["ok"]
