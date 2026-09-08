import json, urllib.request, sys
ov = json.load(urllib.request.urlopen("http://localhost:8083/v1/jobs/overview", timeout=15))
jid = [j["jid"] for j in ov["jobs"] if j["jid"].startswith(sys.argv[1])][0]
base = "http://localhost:8083/v1/jobs/" + jid
d = json.load(urllib.request.urlopen(base, timeout=15))
print("state:", d.get("state"))
for v in d.get("vertices", []):
    print(" ", v["name"][:55], v["status"])
e = json.load(urllib.request.urlopen(base + "/exceptions", timeout=15))
print((e.get("root-exception", "") or "")[:900])
