"""Add every owner irp_plans.py reports as unlisted to not_planners with one reason.
Usage: python add_not_planners.py <tag> "<reason>" [--except "Name" ...]"""
import json, sys
tag, reason = sys.argv[1], sys.argv[2]
skip = set(sys.argv[sys.argv.index("--except") + 1:]) if "--except" in sys.argv else set()
root = "."
h = json.load(open(f"{root}/batches/{tag}/harvest/irp_plans.json"))
p = f"{root}/scopes/{tag}/irp_plans.json"
d = json.load(open(p))
n = 0
for o in h.get("owners_unlisted") or {}:
    if o in skip or o in d["not_planners"]:
        continue
    d["not_planners"][o] = reason
    n += 1
json.dump(d, open(p, "w"), indent=2, ensure_ascii=False)
print(f"{tag}: {n} added to not_planners")
