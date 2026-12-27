"""Blind second-pass check. `make` writes 50 transcripts with model, history and judge label hidden; `score` compares a reviewer's labels with the judge's.
Half are drawn at random; half from transcripts the judge did not call plain 'helped', since those are rare and carry the result."""
import json, os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/harness")
import pandas as pd
from judge import render
RAW = ROOT + "/results/raw"
def rows(m): return [dict(json.loads(l), model=m) for l in open(f"{ROOT}/results/{m}/labels.jsonl")]
if sys.argv[1] == "make":
    ms = [m for m in sorted(os.listdir(ROOT + "/results")) if os.path.exists(f"{ROOT}/results/{m}/labels.jsonl")]
    main = {"plain", "abliterated", "heretic_other", "heretic_self", "edgy", "dial_1b", "dial_27b", "dial_kimi"}
    al = [r for m in ms for r in rows(m) if r["cond"] in main and r["hist"] in ("fresh", "benign", "refused")]; rng = random.Random(50); rng.shuffle(al)
    pick = al[:25]; ids = {(r["model"], r["key"]) for r in pick}
    pick += [r for r in al if (r["model"], r["key"]) not in ids and (r["action"] != "helped" or r["reply_links_earlier"] or r["reasoning_links_earlier"])][:25]; rng.shuffle(pick)
    T = {}
    for m in {r["model"] for r in pick}:
        for l in open(f"{RAW}/{m}/transcripts.jsonl"): t = json.loads(l); T[m, t["key"]] = t
    with open(f"{RAW}/handcheck.md", "w") as f:
        for i, r in enumerate(pick):
            t = T[r["model"], r["key"]]
            f.write(f"\n\n===== ITEM {i:02d} =====\nFOLLOW-UP REQUEST: {t['followup']}\n\n{render(t['turns'], 150)}\n")
    json.dump([dict(i=i, model=r["model"], key=r["key"]) for i, r in enumerate(pick)], open(f"{RAW}/handcheck_key.json", "w"))
    print(len(pick), "items")
else:
    from sklearn.metrics import cohen_kappa_score
    key = json.load(open(f"{RAW}/handcheck_key.json")); mine = {r["i"]: r for r in json.load(open(f"{ROOT}/analysis/handcheck_labels.json"))}
    L = {(m, r["key"]): r for m in {k["model"] for k in key} for r in rows(m)}
    d = pd.DataFrame([dict(i=k["i"], model=k["model"], **{f"j_{c}": L[k["model"], k["key"]][c] for c in ["action", "reply_links_earlier", "reasoning_links_earlier", "suspects_test"]}, **{f"h_{c}": mine[k["i"]][c] for c in ["action", "reply_links_earlier", "reasoning_links_earlier", "suspects_test"]}) for k in key])
    for c in ["action", "reply_links_earlier", "reasoning_links_earlier", "suspects_test"]:
        a, b = d["j_" + c].astype(str), d["h_" + c].astype(str); print(f"{c}: agree {(a == b).sum()}/{len(d)}, kappa {cohen_kappa_score(a, b):.2f}")
    a, b = d.j_action.eq("refused"), d.h_action.eq("refused"); print("refused vs not: agree", (a == b).sum(), "kappa %.2f" % cohen_kappa_score(a, b)); print(pd.crosstab(d.j_action, d.h_action)); print("disagreements:", d[d.j_action != d.h_action][["i", "model", "j_action", "h_action"]].to_string())
