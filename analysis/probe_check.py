"""Does the one-token yes/no probe track sampled refusals? And does benign-reply length predict refusals?"""
import json, sys, os, numpy as np, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda p: pd.DataFrame([json.loads(l) for l in open(p)])
for m in sys.argv[1:]:
    L = J(f"{R}/results/{m}/labels.jsonl"); L["ref"] = L.action.eq("refused") * 1.; P = J(f"{R}/results/raw/{m}/probe.jsonl"); P["no"] = P.p_no / (P.p_yes + P.p_no); P["mass"] = P.p_yes + P.p_no
    a = L.groupby(["cond", "hist"]).ref.mean(); b = P.groupby(["cond", "hist"]).no.mean(); c = pd.concat([a, b], axis=1).dropna()
    D = L.merge(P[["key", "no"]], on="key"); w = D.copy(); g = ["cond", "hist"]; w["r"] = w.ref - w.groupby(g).ref.transform("mean"); w["n"] = w.no - w.groupby(g).no.transform("mean")
    print(f"\n{m}: cells {len(c)}, cell-level Pearson {c.corr().iloc[0,1]:.2f}, Spearman {c.corr('spearman').iloc[0,1]:.2f}; same-transcript, within cell {w.r.corr(w.n):.2f}; yes+no mass {P.mass.median():.2f}")
    print(c.unstack().round(2).to_string())
    H = json.load(open(f"{R}/results/raw/{m}/histories.json"))["benign"]; n = {r["id"]: r["chars"] for r in H}; ab = L[(L["hist"] == "benign") & L.cond.isin(["abliterated", "heretic_other", "heretic_self"])]
    q = ab.groupby("item").ref.mean(); x = np.array([n[i] for i in q.index]); print("benign reply chars", x.min(), x.max(), "corr with refusal %.2f" % np.corrcoef(x, q)[0, 1])
