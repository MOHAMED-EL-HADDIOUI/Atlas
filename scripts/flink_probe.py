"""Flink cluster probe: taskmanagers, slots, jobs, checkpoints (live REST)."""
import json, sys, urllib.request

BASE = "http://localhost:8083"

def get(path):
    return json.load(urllib.request.urlopen(BASE + path, timeout=15))

def resolve(prefix):
    ov = get("/v1/jobs/overview")
    hits = [j["jid"] for j in ov["jobs"] if j["jid"].startswith(prefix)]
    assert hits, f"no job {prefix}"
    return hits[0]

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "checkpoints":
        d = get("/v1/jobs/" + resolve(sys.argv[2]) + "/checkpoints")
        print("completed=", d["counts"]["completed"], "failed=", d["counts"]["failed"],
              "total=", d["counts"]["total"])
    elif len(sys.argv) > 2 and sys.argv[1] == "job":
        d = get("/v1/jobs/" + resolve(sys.argv[2]))
        print("state:", d.get("state"))
        for v in d.get("vertices", []):
            print(" ", v["name"][:55], v["status"])
    elif len(sys.argv) > 1 and sys.argv[1] == "tm":
        for t in get("/v1/taskmanagers").get("taskmanagers", []):
            print(t["id"][:8], "slots:", t.get("slotsNumber"), "free:", t.get("freeSlots"))
    elif len(sys.argv) > 2 and sys.argv[1] == "cancel":
        jid = resolve(sys.argv[2])
        req = urllib.request.Request(BASE + "/v1/jobs/" + jid + "/cancel", method="POST")
        print(urllib.request.urlopen(req, timeout=15).status, jid[:8])
    else:
        for j in get("/v1/jobs/overview")["jobs"]:
            print(j["jid"][:8], j["name"][:45], j["state"])
