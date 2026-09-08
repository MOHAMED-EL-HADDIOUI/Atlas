"""Pipeline DSL: stable internal AST (canonical). Generators consume AST, never raw LLM text."""
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any
import uuid
class Node(BaseModel):
    kind: str; params: dict = {}
class PipelineAST(BaseModel):
    name: str; version: int = 1
    sources: list[Node] = []; reads: list[Node] = []; filters: list[Node] = []
    joins: list[Node] = []; maps: list[Node] = []; aggregations: list[Node] = []
    windows: list[Node] = []; dedup: list[Node] = []; validations: list[Node] = []
    sinks: list[Node] = []
    run_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
def from_spec(spec: dict) -> PipelineAST:
    p = spec.get("pipeline", spec)
    ast = PipelineAST(name=p.get("name","pipeline"))
    ast.sources.append(Node(kind="source", params=p.get("source",{})))
    for t in p.get("transformations",[]):
        if isinstance(t,str): ast.maps.append(Node(kind="map",params={"op":t}))
        else: ast.maps.append(Node(kind="map",params=t))
    for q in p.get("quality",[]):
        ast.validations.append(Node(kind="quality",params=q if isinstance(q,dict) else {"rule":q}))
    ast.sinks.append(Node(kind="sink",params=p.get("sink",{})))
    return ast
