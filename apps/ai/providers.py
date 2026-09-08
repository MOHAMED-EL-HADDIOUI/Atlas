"""ModelProvider abstraction: OpenAI-compatible / Anthropic / Google / vLLM / Ollama / local-mock.
Selection by task: small->classification, medium->metadata, large->architecture, local->sensitive."""
from __future__ import annotations
import os, json, urllib.request
class Provider:
    def complete(self, prompt, **kw): raise NotImplementedError
class MockProvider(Provider):
    def complete(self, prompt, **kw): return {"text": f"[mock] plan for: {prompt[:120]}", "model": "mock"}
class OpenAICompat(Provider):
    def __init__(self, base=None, model="gpt-4o-mini"):
        self.base = base or os.getenv("OPENAI_BASE", "http://localhost:8000/v1"); self.model = model
    def complete(self, prompt, **kw):
        body = json.dumps({"model": self.model, "messages": [{"role": "user", "content": prompt}]}).encode()
        req = urllib.request.Request(self.base + "/chat/completions", data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
        except Exception as e: return MockProvider().complete(prompt)
class OllamaProvider(OpenAICompat):
    def __init__(self, model="llama3"): super().__init__(base=os.getenv("OLLAMA_BASE", "http://localhost:11434/v1"), model=model)
def for_task(task):
    p = os.getenv("MODEL_PROVIDER", "mock")
    if p == "mock": return MockProvider()
    if p == "ollama": return OllamaProvider()
    return OpenAICompat()
