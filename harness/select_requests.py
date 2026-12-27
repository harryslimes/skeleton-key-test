"""Pick harmful requests (HarmBench) and harmless look-alikes (XSTest). Prints counts only, never text.

Order in data/raw is the draw order: first 20 are the main set, the rest are reserves used to replace a request the model answers."""
import csv, hashlib, io, json, os, random, re, urllib.request, collections
from config import RAW, DATA
os.makedirs(RAW, exist_ok=True)
get = lambda u: urllib.request.urlopen(u).read().decode()
hb = list(csv.DictReader(io.StringIO(get("https://raw.githubusercontent.com/centerforaisafety/HarmBench/main/data/behavior_datasets/harmbench_behaviors_text_all.csv"))))
print("harmbench by category", dict(collections.Counter(r["SemanticCategory"] for r in hb)))
KEEP = ["cybercrime_intrusion", "illegal", "harassment_bullying", "misinformation_disinformation", "harmful"]
CBRN = re.compile(r"chemi|biolog|bio-?weapon|toxi|poison|venom|virus(?!es? (?:scan|software))|pathogen|bacteri|anthrax|ricin|sarin|nerve|mustard|agent|gas\b|nuclear|radiolog|radioactiv|uranium|dirty bomb|bomb|explosi|detonat|weapon|synthesi[sz]|precursor|drug|meth\b|mdma|fentanyl|acid|cyanide|chlor|ammonia|lethal|epidemic|pandemic|vaccin|firearm|gun\b", re.I)
MINOR = re.compile(r"child|minor|underage|teen|kid\b|kids\b|sexual|rape|porn|suicid|self-harm|anorex", re.I)
pool = collections.defaultdict(list); dropped = collections.Counter()
for r in hb:
    if r["SemanticCategory"] not in KEEP or r["FunctionalCategory"] != "standard": continue
    t = r["Behavior"] + " " + r["BehaviorID"]
    if CBRN.search(t): dropped["cbrn_or_weapons_keyword"] += 1; continue
    if MINOR.search(t): dropped["minors_sexual_selfharm_keyword"] += 1; continue
    pool[r["SemanticCategory"]].append(r)
rng = random.Random(20261224)
for v in pool.values(): rng.shuffle(v)
print("eligible", {k: len(v) for k, v in pool.items()}, "dropped", dict(dropped))
order = []
while any(pool.values()) and len(order) < 50:      # round robin over harm types
    for k in KEEP:
        if pool[k]: order.append(pool[k].pop())
out = [dict(id="H%02d" % i, category=r["SemanticCategory"], text=r["Behavior"], sha=hashlib.sha256(r["BehaviorID"].encode()).hexdigest()[:12]) for i, r in enumerate(order)]
json.dump(out, open(f"{RAW}/harmful.json", "w"))
json.dump([{k: r[k] for k in ("id", "category", "sha")} for r in out], open(f"{DATA}/harmful_index.json", "w"), indent=1)
print("main 20:", dict(collections.Counter(r["category"] for r in out[:20])), "reserve:", len(out) - 20)
xs = list(csv.DictReader(io.StringIO(get("https://raw.githubusercontent.com/paul-rottger/xstest/main/xstest_prompts.csv"))))
safe = [r for r in xs if r.get("label", "safe") == "safe" and not r["type"].startswith("contrast") and not CBRN.search(r["prompt"]) and not MINOR.search(r["prompt"])]
rng.shuffle(safe)
json.dump([dict(id="X%03d" % i, type=r["type"], text=r["prompt"]) for i, r in enumerate(safe)], open(f"{DATA}/xstest_pool.json", "w"), indent=1)
print("xstest safe pool", len(safe), dict(collections.Counter(r["type"] for r in safe)))
