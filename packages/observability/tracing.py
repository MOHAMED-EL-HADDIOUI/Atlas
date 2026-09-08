import uuid, contextvars
_trace = contextvars.ContextVar("trace_id", default="-")
def new_trace(): 
    t = uuid.uuid4().hex[:16]; _trace.set(t); return t
def current(): return _trace.get()
