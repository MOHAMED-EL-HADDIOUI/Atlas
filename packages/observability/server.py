"""Prometheus /metrics exposition for Python services."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from packages.observability import metrics
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = "\n".join(f"{k} {v}" for k, v in metrics.snapshot().items()).encode() or b"# no metrics\n"
        self.send_response(200); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
if __name__ == "__main__": HTTPServer(("0.0.0.0", 9099), H).serve_forever()
