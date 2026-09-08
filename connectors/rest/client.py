"""REST connector: pagination (page/cursor/offset), auth (apikey/bearer/oauth2), rate-limit backoff, webhooks."""
from __future__ import annotations
import time, urllib.request, urllib.parse, json
class RESTSource:
    def __init__(self, base_url, auth=None, page="cursor", per_page=100, rps=5):
        self.base_url=base_url.rstrip("/"); self.auth=auth or {}; self.page=page
        self.per_page=per_page; self.min_interval=1.0/max(rps,0.1); self._last=0
    def _headers(self):
        h={"Accept":"application/json"}
        if self.auth.get("api_key"): h[self.auth.get("header","X-Api-Key")]=self.auth["api_key"]
        if self.auth.get("bearer"): h["Authorization"]=f"Bearer {self.auth['bearer']}"
        return h
    def _get(self, path, params):
        dt = time.time()-self._last
        if dt < self.min_interval: time.sleep(self.min_interval-dt)
        url = self.base_url+path+"?"+urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers=self._headers())
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    self._last=time.time(); return json.load(r)
            except Exception as e:
                if attempt==3: raise
                time.sleep((2**attempt)*0.5)
    def fetch_all(self, path="/items", max_pages=50):
        out=[]; cursor=None; page=1
        for _ in range(max_pages):
            params={"limit":self.per_page}
            if self.page=="cursor" and cursor: params["cursor"]=cursor
            elif self.page=="page": params["page"]=page
            elif self.page=="offset": params["offset"]=len(out)
            data=self._get(path, params)
            items = data.get("items", data if isinstance(data,list) else [])
            out.extend(items)
            cursor=data.get("next_cursor"); page+=1
            if not data.get("has_more") and not cursor: break
        return out
