"""Tiny AI-plane HTTP server (mock model provider; OpenAI/Anthropic/Ollama adapters plug here)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from .engine import propose
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        n=int(self.headers.get("Content-Length",0)); body=json.loads(self.rfile.read(n) or b"{}")
        resp=propose(body.get("action","analyze"), body.get("evidence",{}), 0.8)
        b=json.dumps(resp).encode(); self.send_response(200)
        self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers()
        self.wfile.write(b)
    def log_message(self,*a): pass
if __name__=="__main__": HTTPServer(("0.0.0.0",8081),H).serve_forever()
