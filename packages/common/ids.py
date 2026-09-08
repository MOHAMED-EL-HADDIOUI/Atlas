import uuid
def new_id(prefix=""): return f"{prefix}{uuid.uuid4().hex[:12]}" if prefix else uuid.uuid4().hex
def run_id(): return new_id("run_")
def plan_id(): return new_id("plan_")
