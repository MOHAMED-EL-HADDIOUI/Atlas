from services.profiler.profiler import profile_path
import sys, json
print(json.dumps(profile_path(sys.argv[1]), indent=2)[:2000])
