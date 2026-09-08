"""Structured JSON logging. Never log secrets or full datasets."""
import json, logging, sys
class JsonFormatter(logging.Formatter):
    def format(self, record):
        base = {"timestamp": self.formatTime(record), "level": record.levelname,
            "service": getattr(record,"service","atlas"), "trace_id": getattr(record,"trace_id","-"),
            "message": record.getMessage()}
        for k in ("dataset_id","run_id","pipeline_id"):
            if hasattr(record,k): base[k]=getattr(record,k)
        return json.dumps(base)
def get_logger(service="atlas"):
    h = logging.StreamHandler(sys.stdout); h.setFormatter(JsonFormatter())
    lg = logging.getLogger(service); lg.handlers=[h]; lg.setLevel(logging.INFO); lg.propagate=False
    return lg
