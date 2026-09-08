"""Flink adapter: renders Flink SQL/DataStream; checkpointing + backpressure via Flink natively."""
from services.pipeline import generators
def render(ast): return generators.to_flink(ast)
