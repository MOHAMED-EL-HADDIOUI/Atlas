"""Durable-workflow-style orchestrator (Temporal-compatible interface; local runner in MVP)."""
from __future__ import annotations
import time
STATES=["DRAFT","DISCOVERING","PROFILED","PLANNED","VALIDATING","READY","RUNNING","SUCCEEDED","FAILED","RETRYING","PAUSED","CANCELLED","ROLLED_BACK"]
TRANSITIONS={"DRAFT":["DISCOVERING"],"DISCOVERING":["PROFILED","FAILED"],"PROFILED":["PLANNED","FAILED"],
  "PLANNED":["VALIDATING","FAILED"],"VALIDATING":["READY","FAILED"],"READY":["RUNNING","CANCELLED"],
  "RUNNING":["SUCCEEDED","FAILED","PAUSED"],"FAILED":["RETRYING","ROLLED_BACK"],"RETRYING":["RUNNING"],
  "PAUSED":["RUNNING","CANCELLED"]}
class Run:
    def __init__(self, pid): self.pid=pid; self.state="DRAFT"; self.log=[("DRAFT",time.time())]
    def move(self, nxt):
        assert nxt in TRANSITIONS.get(self.state,[]), f"illegal {self.state}->{nxt}"
        self.state=nxt; self.log.append((nxt,time.time()))
def with_retry(fn, max_attempts=3, base=0.5):
    import random
    for i in range(max_attempts):
        try: return fn()
        except Exception as e:
            if i==max_attempts-1: raise
            time.sleep(base*(2**i)*(0.5+random.random()*0.5))
