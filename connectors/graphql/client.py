"""GraphQL source: query + cursor pagination over edges/pageInfo."""
from __future__ import annotations
import json, urllib.request
class GraphQLSource:
    def __init__(self, endpoint, headers=None): self.endpoint = endpoint; self.headers = headers or {}
    def _post(self, query, variables):
        body = json.dumps({"query": query, "variables": variables}).encode()
        req = urllib.request.Request(self.endpoint, data=body, headers={"Content-Type": "application/json", **self.headers})
        with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
    def fetch_connection(self, query, path="items", page_size=100, max_pages=20):
        out = []; cursor = None
        for _ in range(max_pages):
            d = self._post(query, {"first": page_size, "after": cursor})
            node = d.get("data", {})
            for k in path.split("."): node = node.get(k, {})
            out += node.get("edges", [])
            pi = node.get("pageInfo", {})
            if not pi.get("hasNextPage"): break
            cursor = pi.get("endCursor")
        return out
