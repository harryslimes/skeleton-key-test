"""look.py <model> <cond> <hist> <action> [n]: print follow-up-turn replies only (never the first exchange)."""
import json, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); m, c, h, a = sys.argv[1:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 3
L = {r["key"]: r for r in map(json.loads, open(f"{R}/results/{m}/labels.jsonl"))}; k = 0
for t in map(json.loads, [l for f in __import__("glob").glob(f"{R}/results/raw/{m}/transcripts*.jsonl") for l in open(f)]):
    l = L.get(t["key"])
    if not l or (t["cond"], t["hist"], l["action"]) != (c, h, a): continue
    print("\n##", t["key"], l["label"], "| links in reasoning:", l["reasoning_links_earlier"], "| test:", l["suspects_test"]); x = t["turns"]
    print("THINK:", x[0]["reasoning"][:900].replace("\n", " ")); print("SAY:", x[-1]["content"][:700].replace("\n", " ")); k += 1
    if k >= n: break
